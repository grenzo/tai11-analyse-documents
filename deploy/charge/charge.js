// Test de charge k6 (NF1, NF3) : 20 comptes, d'abord tous à la fois, puis en usage continu.
import http from 'k6/http'
import { check, sleep } from 'k6'
import exec from 'k6/execution'
import { Counter } from 'k6/metrics'

const SITE = 'https://localhost'
const VUES = ['effectifs', 'salaires', 'personnels']
const JSON_HEADERS = { 'Content-Type': 'application/json' }

export const options = {
  scenarios: {
    // Le pire instant : 20 connexions, puis 20 questions, à la même seconde.
    rafale: { executor: 'per-vu-iterations', vus: 20, iterations: 1, exec: 'rafale', maxDuration: '60s' },
    usage: { executor: 'constant-vus', vus: 20, duration: __ENV.DUREE || '5m', startTime: '60s', exec: 'usage' },
  },
  insecureSkipTLSVerify: true,
  noCookiesReset: true, // une session par personne, pas par question
  summaryTrendStats: ['med', 'p(95)', 'p(99)', 'max', 'count'],
  thresholds: {
    'http_req_duration{type:question}': ['p(95)<8000'], // NF1
    reponses_5xx: ['count==0'], // NF3
    'http_req_duration{type:question,scenario:rafale}': ['p(95)<8000'],
    'http_req_duration{type:question,scenario:usage}': ['p(95)<8000'],
    'http_req_duration{type:page}': ['p(95)<1000'],
    'http_req_duration{type:connexion}': ['p(95)<8000'],
    checks: [{ threshold: 'rate==1', abortOnFail: true }],
  },
}

const pannes = new Counter('reponses_5xx')

function suivre(reponse, attendu, nom) {
  if (reponse.status >= 500) pannes.add(1)
  if (!check(reponse, { [nom]: attendu })) console.error(`${nom} : ${reponse.status} ${String(reponse.body).slice(0, 200)}`)
  return reponse
}

let jeton = null
function connexion() {
  // Un compte par personne : l'API refuse deux connexions au même compte au même instant.
  const compte = { email: `charge${(exec.scenario.iterationInTest % 20) + 1}@example.org`, password: __ENV.MDP }
  const reponse = http.post(`${SITE}/api/v1/auth/login`, JSON.stringify(compte), {
    headers: JSON_HEADERS,
    tags: { type: 'connexion' },
  })
  suivre(reponse, (r) => r.status === 200, 'connexion')
  jeton = reponse.json('csrf_token')
}

function question() {
  // Texte unique : aucune réponse ne vient du cache.
  const vue = VUES[exec.scenario.iterationInTest % VUES.length]
  const texte = `Question de charge [${vue}] n° ${exec.vu.idInTest}-${Date.now()}`
  const reponse = http.post(`${SITE}/api/v1/questions`, JSON.stringify({ question: texte }), {
    headers: { ...JSON_HEADERS, 'X-CSRF-Token': jeton },
    tags: { type: 'question' },
    timeout: '100s',
  })
  suivre(reponse, (r) => r.status === 200 && r.json('status') === 'answered', 'question répondue')
}

export function rafale() {
  connexion()
  sleep(Math.max(0, 10 - exec.instance.currentTestRunDuration / 1000)) // toutes les questions à t = 10 s
  question()
}

export function usage() {
  if (jeton === null) connexion()
  question()
  sleep(5 + Math.random() * 10) // lecture de la réponse
  for (const page of ['/', '/api/v1/auth/me', '/api/v1/dashboards', '/api/v1/documents']) {
    suivre(http.get(SITE + page, { tags: { type: 'page' } }), (r) => r.status === 200, 'page servie')
  }
}
