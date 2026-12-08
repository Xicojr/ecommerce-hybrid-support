# ruff: noqa: E501
"""Gera `docs/EXECUTIVE_REPORT.pdf` (5 páginas, com Executive Summary de 1 página).

Usa Google Chrome headless (`--print-to-pdf`) sobre um layout HTML/CSS A4 dedicado.
Uso:
    python scripts/build_executive_pdf.py
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PDF = ROOT / "docs" / "EXECUTIVE_REPORT.pdf"

HTML = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<title>Relatório Executivo — M1D1 · Loja Aurora</title>
<style>
  @page {
    size: A4;
    margin: 14mm 15mm 15mm 15mm;
  }
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
    color: #1c1917;
    font-size: 9.6pt;
    line-height: 1.48;
    margin: 0;
  }
  .page {
    page-break-after: always;
    position: relative;
  }
  .page:last-child { page-break-after: auto; }
  .eyebrow {
    font-size: 7.5pt;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #78716c;
    font-weight: 700;
  }
  .hero {
    background: #1c1917;
    color: #fafaf9;
    padding: 18px 22px;
    border-radius: 10px;
    margin-bottom: 14px;
  }
  .hero h1 {
    margin: 6px 0 4px 0;
    font-size: 18pt;
    line-height: 1.2;
    color: #ffffff;
  }
  .hero p {
    margin: 0;
    color: #d6d3d1;
    font-size: 9.5pt;
  }
  .hero .tag {
    display: inline-block;
    background: #f59e0b;
    color: #1c1917;
    font-weight: 700;
    font-size: 7.5pt;
    padding: 2px 8px;
    border-radius: 99px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }
  h2 {
    font-size: 12.5pt;
    color: #1c1917;
    margin: 14px 0 6px 0;
    padding-bottom: 4px;
    border-bottom: 1.5px solid #e7e5e4;
  }
  h3 {
    font-size: 10pt;
    color: #292524;
    margin: 10px 0 4px 0;
  }
  p { margin: 0 0 8px 0; }
  ul, ol { margin: 4px 0 10px 0; padding-left: 18px; }
  li { margin-bottom: 3px; }
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 9px;
    margin: 12px 0 14px 0;
  }
  .kpi {
    border: 1px solid #e7e5e4;
    border-radius: 8px;
    padding: 10px 11px;
    background: #fafaf9;
  }
  .kpi .label { font-size: 7.5pt; color: #57534e; display: block; }
  .kpi .val { font-size: 14pt; font-weight: 700; color: #1c1917; margin: 2px 0; display: block; }
  .kpi .sub { font-size: 7.3pt; color: #78716c; display: block; }
  .kpi.accent { background: #ecfdf5; border-color: #a7f3d0; }
  .kpi.accent .val { color: #047857; }
  .callout {
    background: #fffbeb;
    border-left: 3.5px solid #d97706;
    padding: 10px 13px;
    border-radius: 0 8px 8px 0;
    margin: 10px 0 12px 0;
  }
  .callout.dark {
    background: #f5f5f4;
    border-left-color: #1c1917;
  }
  .two-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin: 8px 0;
  }
  .card {
    border: 1px solid #e7e5e4;
    border-radius: 8px;
    padding: 10px 12px;
    background: #ffffff;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 8.4pt;
  }
  th, td {
    border: 1px solid #e7e5e4;
    padding: 6px 7px;
    text-align: left;
    vertical-align: top;
  }
  th {
    background: #f5f5f4;
    font-weight: 700;
    color: #292524;
  }
  td.num, th.num { text-align: right; }
  tr.total td {
    background: #1c1917;
    color: #ffffff;
    font-weight: 700;
  }
  td.win, th.win {
    background: #ecfdf5;
    color: #065f46;
    font-weight: 700;
  }
  tr.total td.win {
    background: #047857;
    color: #ffffff;
  }
  .bars { margin: 10px 0 6px 0; }
  .bar-row {
    display: grid;
    grid-template-columns: 135px 1fr 58px;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
    font-size: 8.5pt;
  }
  .bar-track {
    background: #e7e5e4;
    height: 11px;
    border-radius: 99px;
    overflow: hidden;
  }
  .bar-fill { height: 100%; border-radius: 99px; background: #78716c; }
  .bar-fill.win { background: #059669; }
  .flow {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 7px;
    margin: 10px 0 12px 0;
  }
  .step {
    border: 1px solid #d6d3d1;
    border-radius: 8px;
    padding: 8px 9px;
    background: #fafaf9;
    font-size: 8pt;
  }
  .step strong { display: block; font-size: 8.3pt; margin-bottom: 3px; color: #1c1917; }
  .step.l0 { border-top: 3px solid #e11d48; }
  .step.l1 { border-top: 3px solid #059669; }
  .step.l2 { border-top: 3px solid #0284c7; }
  .step.l3 { border-top: 3px solid #7c3aed; }
  .step.l4 { border-top: 3px solid #d97706; }
  .badge {
    display: inline-block;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 7.5pt;
    font-weight: 700;
  }
  .badge.high { background: #fee2e2; color: #991b1b; }
  .badge.med { background: #fef3c7; color: #92400e; }
  .badge.ok { background: #d1fae5; color: #065f46; }
  code {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 7.8pt;
    background: #f5f5f4;
    padding: 1px 4px;
    border-radius: 3px;
  }
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #e7e5e4;
    padding-bottom: 5px;
    margin-bottom: 10px;
    font-size: 7.8pt;
    color: #78716c;
  }
  .footer-note {
    margin-top: 12px;
    padding-top: 6px;
    border-top: 1px solid #e7e5e4;
    font-size: 7.5pt;
    color: #78716c;
    display: flex;
    justify-content: space-between;
  }
</style>
</head>
<body>

<!-- ==================== PÁGINA 1: EXECUTIVE SUMMARY ==================== -->
<section class="page">
  <div class="hero">
    <span class="tag">Relatório Executivo · M1D1</span>
    <h1>Atendimento Híbrido com IA para E-commerce</h1>
    <p>Avaliação de caso de uso real, matriz de decisão ponderada e protótipo funcional — Loja Aurora</p>
  </div>

  <span class="eyebrow">Executive Summary (1 página)</span>
  <h2 style="margin-top: 4px;">1. Contexto e Decisão Recomendada</h2>
  <p>
    A <strong>Loja Aurora</strong> recebe cerca de <strong>25.000 solicitações de suporte por mês</strong>, hoje
    100% atendidas por humanos, com <strong>tempo médio de resposta de 9 horas</strong>, alto custo operacional e
    queda gradual na satisfação. As dúvidas mais recorrentes concentram-se em rastreio de pedidos, trocas, prazos de
    entrega e reembolsos — perguntas previsíveis na regra de negócio, porém expressas com forte variação linguística.
  </p>

  <div class="callout">
    <strong>Recomendação para a Diretoria:</strong> adotar uma <strong>Arquitetura Híbrida em Camadas</strong>
    (Guardrails → Regras Determinísticas → Classificador ML → LLM Controlado com RAG → Escalonamento Humano).
    Na matriz ponderada de 6 critérios, a solução híbrida obteve <strong>4,55 / 5,00</strong>, superando
    Regras puras (3,90), Classificador ML puro (3,60) e LLM puro (3,10).
  </div>

  <div class="kpi-grid">
    <div class="kpi accent">
      <span class="label">Score na Matriz</span>
      <span class="val">4,55 / 5,0</span>
      <span class="sub">+47% acima do LLM puro</span>
    </div>
    <div class="kpi">
      <span class="label">Redução de SLA</span>
      <span class="val">9h → &lt; 1s</span>
      <span class="sub">Camadas 1–2 em &lt; 300 ms</span>
    </div>
    <div class="kpi accent">
      <span class="label">Economia em Tokens</span>
      <span class="val">~75%</span>
      <span class="sub">US$ 1,52 vs US$ 6,08 / 25k</span>
    </div>
    <div class="kpi">
      <span class="label">Governança</span>
      <span class="val">100%</span>
      <span class="sub">Fontes citadas + auditoria</span>
    </div>
  </div>

  <div class="two-col">
    <div class="card">
      <h3 style="margin-top: 0;">Por que NÃO "usar LLM em tudo"?</h3>
      <ul>
        <li><strong>Custo desnecessário:</strong> 65–75% das dúvidas são previsíveis e podem ser respondidas a custo marginal zero.</li>
        <li><strong>Risco de alucinação:</strong> atendimento exige aderência estrita a políticas de troca, reembolso e prazos.</li>
        <li><strong>Overengineering:</strong> não há planejamento multi-etapas que justifique agentes autônomos complexos.</li>
      </ul>
    </div>
    <div class="card">
      <h3 style="margin-top: 0;">O que já está demonstrado no protótipo</h3>
      <ul>
        <li><strong>Pipeline completo em produção local:</strong> Flask + scikit-learn + OpenAI <code>gpt-4o-mini</code> + Supabase <code>pgvector</code>.</li>
        <li><strong>Painel operacional:</strong> fila de tickets escalonados, base de conhecimento editável e dashboard de KPIs ao vivo.</li>
        <li><strong>Qualidade verificada:</strong> 24 testes automatizados passando e validação cruzada 5-fold do classificador.</li>
      </ul>
    </div>
  </div>

  <h3>Impacto Esperado no Negócio</h3>
  <ul>
    <li><strong>Velocidade:</strong> resposta instantânea 24/7 para dúvidas repetitivas e consulta automática de pedidos.</li>
    <li><strong>Custo operacional:</strong> menor dependência de atendimento humano no Nível 1 e corte de ~75% no uso de LLM frente a uma abordagem 100% generativa.</li>
    <li><strong>Qualidade e confiança:</strong> respostas padronizadas, citações explícitas das políticas oficiais e transbordo transparente para atendentes humanos em casos de baixa confiança.</li>
  </ul>

  <div class="footer-note">
    <span>Loja Aurora · Avaliação de Caso de Uso de IA (M1D1)</span>
    <span>Página 1 de 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 2: PROBLEMA + MATRIZ PONDERADA ==================== -->
<section class="page">
  <div class="page-header">
    <span>Loja Aurora · Relatório Executivo M1D1</span>
    <span>Análise do Problema &amp; Matriz de Decisão</span>
  </div>

  <h2>2. Natureza do Problema (Framework da Disciplina)</h2>
  <table>
    <thead>
      <tr>
        <th style="width: 24%;">Categoria</th>
        <th style="width: 18%;">Avaliação</th>
        <th>Evidência no Cenário da Loja Aurora</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Determinístico</strong></td>
        <td>Parcialmente</td>
        <td>Horário de atendimento, prazos padrão, frete grátis, consulta de pedido por número e regras de devolução.</td>
      </tr>
      <tr>
        <td><strong>Previsão (ML)</strong></td>
        <td>Não</td>
        <td>O objetivo não é prever demanda ou valores numéricos, mas interpretar linguagem natural e rotear corretamente.</td>
      </tr>
      <tr>
        <td><strong>Linguagem / Interpretação</strong></td>
        <td>Sim</td>
        <td>Forte variação linguística: <em>"Meu pedido sumiu"</em>, <em>"Ainda não recebi"</em>, <em>"O rastreio mostra entregue, mas não chegou nada"</em>.</td>
      </tr>
      <tr>
        <td><strong>Autonomia / Agentes</strong></td>
        <td>Limitado</td>
        <td>Não exige planejamento multi-etapas nem execução autônoma contínua; agentes autônomos seriam overengineering.</td>
      </tr>
    </tbody>
  </table>

  <h2>3. Matriz Comparativa Ponderada (Critérios Mensuráveis)</h2>
  <p>
    Cada alternativa foi avaliada em <strong>6 critérios de negócio</strong> numa escala de <strong>1 (pior)</strong>
    a <strong>5 (melhor)</strong>, ponderados conforme a prioridade executiva (soma dos pesos = 100%). O valor entre
    parênteses mostra a contribuição ponderada de cada critério.
  </p>

  <table>
    <thead>
      <tr>
        <th>#</th>
        <th>Critério de Decisão</th>
        <th class="num">Peso</th>
        <th class="num">A · Regras</th>
        <th class="num">B · ML (Classif.)</th>
        <th class="num">C · LLM Puro</th>
        <th class="num win">Sistema Híbrido</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>1</td>
        <td><strong>Custo operacional recorrente</strong> (menor custo = nota maior)</td>
        <td class="num">25%</td>
        <td class="num">5 (1,25)</td>
        <td class="num">4 (1,00)</td>
        <td class="num">2 (0,50)</td>
        <td class="num win">4 (1,00)</td>
      </tr>
      <tr>
        <td>2</td>
        <td><strong>Controle de risco / alucinação</strong> (aderência a políticas)</td>
        <td class="num">20%</td>
        <td class="num">5 (1,00)</td>
        <td class="num">4 (0,80)</td>
        <td class="num">2 (0,40)</td>
        <td class="num win">5 (1,00)</td>
      </tr>
      <tr>
        <td>3</td>
        <td><strong>Adequação semântica &amp; UX</strong> (variação linguística)</td>
        <td class="num">20%</td>
        <td class="num">1 (0,20)</td>
        <td class="num">3 (0,60)</td>
        <td class="num">5 (1,00)</td>
        <td class="num win">5 (1,00)</td>
      </tr>
      <tr>
        <td>4</td>
        <td><strong>Escalabilidade &amp; SLA</strong> (absorver 25k+ tickets/mês)</td>
        <td class="num">15%</td>
        <td class="num">3 (0,45)</td>
        <td class="num">4 (0,60)</td>
        <td class="num">4 (0,60)</td>
        <td class="num win">5 (0,75)</td>
      </tr>
      <tr>
        <td>5</td>
        <td><strong>Explicabilidade &amp; auditoria</strong> (rastreabilidade)</td>
        <td class="num">10%</td>
        <td class="num">5 (0,50)</td>
        <td class="num">3 (0,30)</td>
        <td class="num">2 (0,20)</td>
        <td class="num win">4 (0,40)</td>
      </tr>
      <tr>
        <td>6</td>
        <td><strong>Tempo de implementação / time-to-value</strong></td>
        <td class="num">10%</td>
        <td class="num">5 (0,50)</td>
        <td class="num">3 (0,30)</td>
        <td class="num">4 (0,40)</td>
        <td class="num win">4 (0,40)</td>
      </tr>
      <tr class="total">
        <td></td>
        <td>Score Final Ponderado (máximo 5,00)</td>
        <td class="num">100%</td>
        <td class="num">3,90</td>
        <td class="num">3,60</td>
        <td class="num">3,10</td>
        <td class="num win">4,55</td>
      </tr>
    </tbody>
  </table>

  <h3>Comparativo Visual dos Scores</h3>
  <div class="bars">
    <div class="bar-row">
      <span><strong>Sistema Híbrido</strong></span>
      <div class="bar-track"><div class="bar-fill win" style="width: 91%;"></div></div>
      <span style="text-align: right; font-weight: 700; color: #047857;">4,55 / 5</span>
    </div>
    <div class="bar-row">
      <span>A · Regras puras</span>
      <div class="bar-track"><div class="bar-fill" style="width: 78%;"></div></div>
      <span style="text-align: right;">3,90 / 5</span>
    </div>
    <div class="bar-row">
      <span>B · Classificador ML</span>
      <div class="bar-track"><div class="bar-fill" style="width: 72%;"></div></div>
      <span style="text-align: right;">3,60 / 5</span>
    </div>
    <div class="bar-row">
      <span>C · LLM puro</span>
      <div class="bar-track"><div class="bar-fill" style="width: 62%;"></div></div>
      <span style="text-align: right;">3,10 / 5</span>
    </div>
  </div>

  <div class="callout dark">
    <strong>Por que o resultado é decisivo:</strong> o Sistema Híbrido é a única alternativa que combina nota máxima em
    <em>Adequação Semântica</em> (5) e <em>Controle de Risco</em> (5) sem sacrificar <em>Custo Operacional</em> (4).
    O LLM puro fica em último lugar (3,10) devido aos pesos de custo (25%) e risco/alucinação (20%).
  </div>

  <div class="footer-note">
    <span>Fonte: <code>docs/CASE_ANALYSIS.md</code></span>
    <span>Página 2 de 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 3: ARQUITETURA + RASTREABILIDADE KPI ==================== -->
<section class="page">
  <div class="page-header">
    <span>Loja Aurora · Relatório Executivo M1D1</span>
    <span>Arquitetura Híbrida &amp; KPIs Rastreáveis no Código</span>
  </div>

  <h2>4. Arquitetura do Sistema Híbrido Implementado</h2>
  <p>
    Cada mensagem do cliente atravessa o pipeline em <code>app/services/pipeline.py</code>, parando na camada mais
    barata e previsível capaz de resolvê-la com segurança. Todo passo grava um <em>trace</em> auditável na tabela
    <code>messages</code> do Supabase.
  </p>

  <div class="flow">
    <div class="step l0">
      <strong>0 · Guardrails</strong>
      Bloqueia prompt injection e abuso; encaminha cliente irritado ao humano.
      <br><code>guardrails.py</code>
    </div>
    <div class="step l1">
      <strong>1 · Regras</strong>
      Casos determinísticos (horário, devolução, frete). Custo zero.
      <br><code>rules_engine.py</code>
    </div>
    <div class="step l2">
      <strong>2 · Classificador</strong>
      TF-IDF + Reg. Logística (7 intenções) + consulta de pedido + sinais de nuance.
      <br><code>classifier.py</code>
    </div>
    <div class="step l3">
      <strong>3 · LLM + RAG</strong>
      <code>gpt-4o-mini</code> restrito a fontes oficiais (<code>pgvector</code>) + JSON Schema.
      <br><code>retriever.py / llm.py</code>
    </div>
    <div class="step l4">
      <strong>4 · Humano</strong>
      Baixa confiança ou falta de fonte abre ticket na mesma conversa.
      <br><code>escalation.py</code>
    </div>
  </div>

  <h2>5. Rastreabilidade: Matriz de Decisão → KPIs no Código</h2>
  <p>
    Para que a recomendação seja <strong>demonstrável em operação</strong>, cada critério da matriz está amarrado a
    métricas calculadas em <code>app/services/metrics.py</code> (API <code>GET /api/v1/metrics</code>) e exibidas em
    tempo real no painel <code>/painel/metricas</code> (<code>app/templates/panel/metrics.html</code>).
  </p>

  <table>
    <thead>
      <tr>
        <th style="width: 23%;">Critério da Matriz (Peso)</th>
        <th style="width: 27%;">KPI Operacional</th>
        <th style="width: 26%;">Campo em <code>metrics.py</code></th>
        <th style="width: 24%;">Meta Alvo</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Custo operacional (25%)</strong></td>
        <td>% de tickets que acionam LLM e economia vs. "LLM em tudo"</td>
        <td><code>llm_usage_rate</code>, <code>cost.savings_percent</code>, <code>projection_monthly</code></td>
        <td>&lt; 30% no LLM (economia &gt; 70% em tokens)</td>
      </tr>
      <tr>
        <td><strong>Controle de risco (20%)</strong></td>
        <td>Taxa de escalonamento por baixa confiança / ausência de fonte</td>
        <td><code>escalation_rate</code>, <code>tickets.open</code> / <code>resolved</code></td>
        <td>0% de resposta sem fonte citada na Camada 3</td>
      </tr>
      <tr>
        <td><strong>Adequação semântica (20%)</strong></td>
        <td>Taxa de automação ponta a ponta (Regras + ML + LLM)</td>
        <td><code>automation_rate</code>, <code>layers[*].percent</code></td>
        <td>&ge; 75% resolvidos automaticamente</td>
      </tr>
      <tr>
        <td><strong>Escalabilidade &amp; SLA (15%)</strong></td>
        <td>Latência média automática vs. baseline humano de 9h</td>
        <td><code>avg_auto_latency_ms</code>, <code>baseline_human_hours</code></td>
        <td>&lt; 300 ms (Camadas 1–2) e &lt; 3 s (Camada 3)</td>
      </tr>
      <tr>
        <td><strong>Explicabilidade (10%)</strong></td>
        <td>Camada, intenção, confiança, fontes e trace por mensagem</td>
        <td>Tabela <code>messages</code> (<code>layer</code>, <code>intent</code>, <code>confidence</code>, <code>sources</code>)</td>
        <td>100% das respostas auditáveis</td>
      </tr>
      <tr>
        <td><strong>Governança / segurança</strong></td>
        <td>Taxa de bloqueio a prompt injection / uso indevido</td>
        <td><code>blocked_rate</code></td>
        <td>100% bloqueado + registrado</td>
      </tr>
    </tbody>
  </table>

  <h3>Simulação Financeira para 25.000 Tickets/Mês (<code>gpt-4o-mini</code>)</h3>
  <p>
    Assumindo média de 900 tokens de entrada e 180 de saída por chamada (US$ 0,15/1M in; US$ 0,60/1M out):
    um modelo <strong>"LLM em tudo"</strong> consome 27M tokens/mês (~US$ 6,08/mês em API, mas com maior latência e
    exposição a alucinação em 100% dos atendimentos). No <strong>Sistema Híbrido</strong> (25% no LLM), o consumo cai
    para ~US$ 1,52/mês (<strong>-75%</strong>), enquanto 75% do volume responde em milissegundos a custo marginal zero
    — e a redução principal de OPEX vem da absorção do Nível 1 humano.
  </p>

  <div class="footer-note">
    <span>Código rastreável: <code>app/services/pipeline.py</code> · <code>app/services/metrics.py</code></span>
    <span>Página 3 de 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 4: RISCOS + GOVERNANÇA + ANTI-PATTERNS ==================== -->
<section class="page">
  <div class="page-header">
    <span>Loja Aurora · Relatório Executivo M1D1</span>
    <span>Mapa de Riscos, Governança &amp; Anti-Patterns</span>
  </div>

  <h2>6. Mapa de Riscos e Mitigações Implementadas</h2>
  <p>
    Todos os riscos levantados na avaliação do caso foram convertidos em controles técnicos verificáveis no código:
  </p>

  <table>
    <thead>
      <tr>
        <th style="width: 22%;">Risco</th>
        <th style="width: 10%;">Impacto</th>
        <th style="width: 40%;">Mitigação Adotada</th>
        <th style="width: 28%;">Evidência no Código</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Hallucinations</strong></td>
        <td><span class="badge high">Alto</span></td>
        <td>RAG restrito a fontes oficiais, temperatura 0.1, saída estruturada (JSON Schema) e validação obrigatória de fontes + confiança mínima.</td>
        <td><code>services/retriever.py</code><br><code>services/llm.py</code> (<code>validate()</code>)</td>
      </tr>
      <tr>
        <td><strong>Crescimento de custo</strong></td>
        <td><span class="badge med">Médio</span></td>
        <td>Roteamento em camadas com thresholds configuráveis via <code>.env</code>, contagem de tokens e projeção mensal no painel.</td>
        <td><code>services/pipeline.py</code><br><code>services/metrics.py</code></td>
      </tr>
      <tr>
        <td><strong>Interpretação incorreta de políticas</strong></td>
        <td><span class="badge high">Alto</span></td>
        <td>Base de conhecimento fechada (<code>faq</code>, <code>policy</code>, <code>operational</code>), versionada e editável apenas por atendentes autenticados.</td>
        <td><code>supabase/migrations/002_*.sql</code><br><code>services/knowledge.py</code></td>
      </tr>
      <tr>
        <td><strong>Perda de confiança do usuário</strong></td>
        <td><span class="badge med">Médio</span></td>
        <td>Escalonamento automático para humano em qualquer falha, timeout ou confiança &lt; 0,70, mantendo o histórico na mesma conversa.</td>
        <td><code>services/escalation.py</code><br><code>services/tickets.py</code></td>
      </tr>
      <tr>
        <td><strong>Uso indevido / prompt abuse</strong></td>
        <td><span class="badge med">Médio</span></td>
        <td>Camada 0 de guardrails (limite de tamanho, regex de prompt injection, redirecionamento de linguagem ofensiva) + monitoramento de taxa.</td>
        <td><code>services/guardrails.py</code><br><code>tests/test_rules_and_guardrails.py</code></td>
      </tr>
    </tbody>
  </table>

  <h2>7. Verificação de Anti-Patterns</h2>
  <div class="two-col">
    <div class="card">
      <p><span class="badge ok">EVITADO</span> <strong>Uso por hype</strong></p>
      <p style="margin-bottom: 0;">A escolha foi justificada pela matriz ponderada (4,55 vs. 3,10 do LLM puro), mantendo regras e ML onde são superiores.</p>
    </div>
    <div class="card">
      <p><span class="badge ok">EVITADO</span> <strong>Overengineering</strong></p>
      <p style="margin-bottom: 0;">Não foram adotados agentes autônomos ou cadeias multi-etapas; o fluxo é linear, previsível e fácil de manter.</p>
    </div>
    <div class="card">
      <p><span class="badge ok">EVITADO</span> <strong>Ignorar custo</strong></p>
      <p style="margin-bottom: 0;">Thresholds e roteamento reduzem drasticamente chamadas ao LLM, com economia medida continuamente no painel.</p>
    </div>
    <div class="card">
      <p><span class="badge ok">EVITADO</span> <strong>Ignorar risco</strong></p>
      <p style="margin-bottom: 0;">Cada risco do mapa possui mecanismo de bloqueio, validação ou escalonamento humano coberto por testes automatizados.</p>
    </div>
  </div>

  <h2>8. Controles Operacionais e Segurança</h2>
  <ul>
    <li><strong>Autenticação de atendentes:</strong> senhas com hash <code>bcrypt</code> e sessão assinada em cookie <code>HttpOnly</code> / <code>SameSite=Lax</code> (rotas <code>/painel/*</code> e <code>/api/v1/tickets|metrics|knowledge|rules</code> protegidas).</li>
    <li><strong>Resiliência (Graceful Degradation):</strong> na ausência de credenciais externas, o sistema degrada com segurança para store em memória, busca lexical TF-IDF e fallback extrativo; em erro de API do LLM, escalona automaticamente para humano.</li>
    <li><strong>Governança sem redeploy:</strong> novas regras (Camada 1) e documentos oficiais (Camada 3) podem ser publicados e reindexados no <code>pgvector</code> diretamente pelo painel.</li>
  </ul>

  <div class="footer-note">
    <span>Segurança e governança: <code>app/services/auth.py</code> · <code>app/services/guardrails.py</code></span>
    <span>Página 4 de 5</span>
  </div>
</section>

<!-- ==================== PÁGINA 5: ROADMAP + EVIDÊNCIA + CONCLUSÃO ==================== -->
<section class="page">
  <div class="page-header">
    <span>Loja Aurora · Relatório Executivo M1D1</span>
    <span>Plano de Adoção, Validação Técnica &amp; Conclusão</span>
  </div>

  <h2>9. Plano de Adoção em Fases (Piloto → Escala)</h2>
  <table>
    <thead>
      <tr>
        <th style="width: 18%;">Fase</th>
        <th style="width: 16%;">Horizonte</th>
        <th style="width: 38%;">Escopo de Entrega</th>
        <th style="width: 28%;">Critério de Avanço (Gate)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Fase 1 · Piloto</strong></td>
        <td>Semanas 1–4</td>
        <td>Ativar Camadas 0–3 para 20% do tráfego web, com revisão diária dos tickets escalonados e curadoria da base oficial.</td>
        <td>Zero violações de política; latência Camadas 1–2 &lt; 300 ms; CSAT &ge; baseline.</td>
      </tr>
      <tr>
        <td><strong>Fase 2 · Calibração</strong></td>
        <td>Semanas 5–8</td>
        <td>Re-treinar classificador ML com tickets reais rotulados, ajustar thresholds de confiança e expandir regras de alta frequência.</td>
        <td>Automação &ge; 70%; uso de LLM &lt; 30% do volume; F1 macro do classificador &ge; 0,88.</td>
      </tr>
      <tr>
        <td><strong>Fase 3 · Escala</strong></td>
        <td>Semanas 9–12</td>
        <td>100% do volume web + integração com ERP real para rastreio/cancelamento e expansão para canal WhatsApp.</td>
        <td>SLA médio &lt; 5 min (incluindo fila humana) e redução sustentada de OPEX.</td>
      </tr>
    </tbody>
  </table>

  <h2>10. Evidência Técnica do Protótipo Entregue</h2>
  <div class="two-col">
    <div class="card">
      <h3 style="margin-top: 0;">Verificação Automatizada</h3>
      <ul>
        <li><strong>24 testes automatizados (<code>pytest</code>):</strong> cobrem guardrails, regras, classificador, consulta de pedidos, validação do LLM, roteamento completo, autenticação, tickets, métricas e telas web — <strong>100% aprovados</strong>.</li>
        <li><strong>Lint e formatação (<code>ruff</code>):</strong> 0 erros em 54 arquivos.</li>
        <li><strong>Banco de dados:</strong> 7 migrations SQL prontas para Supabase + extensão <code>pgvector</code>.</li>
      </ul>
    </div>
    <div class="card">
      <h3 style="margin-top: 0;">Avaliação do Classificador (Camada 2)</h3>
      <ul>
        <li><strong>Dataset inicial:</strong> 175 exemplos rotulados em 7 classes (<code>data/intents_dataset.csv</code>).</li>
        <li><strong>Validação cruzada 5-fold:</strong> <strong>78,3% de acurácia</strong> (F1 de 0,92 em cancelamento, 0,86 em rastreio e 0,85 em reembolso).</li>
        <li><strong>Segurança no roteamento:</strong> mensagens abaixo do threshold (0,60) ou com sinais de complexidade seguem automaticamente para a Camada 3.</li>
      </ul>
    </div>
  </div>

  <h2>11. Conclusão Executiva</h2>
  <p>
    O melhor resultado para a Loja Aurora não é "colocar IA generativa em tudo", mas aplicar <strong>o nível exato de
    inteligência que cada interação exige</strong>. O sistema híbrido resolve o determinístico com regras, roteia com
    ML de baixo custo, usa LLM controlado com RAG apenas diante de complexidade semântica e garante segurança
    operacional com escalonamento humano e KPIs auditáveis.
  </p>

  <div class="callout" style="margin-top: 14px;">
    <strong>Síntese da decisão estratégica:</strong> a habilidade mais valiosa em Engenharia de IA não é apenas saber
    implementar modelos, mas saber <em>quando usar</em>, <em>quando não usar</em> e <em>como medir e governar</em> o
    impacto real no negócio.
  </div>

  <div class="footer-note">
    <span>Repositório: <code>github.com/Xicojr/ecommerce-hybrid-support</code></span>
    <span>Página 5 de 5</span>
  </div>
</section>

</body>
</html>
"""


def main() -> None:
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Google Chrome/Chromium não encontrado para gerar o PDF.")

    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tmp:
        tmp.write(HTML)
        html_path = Path(tmp.name)

    try:
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--print-to-pdf-no-header",
                f"--print-to-pdf={OUTPUT_PDF}",
                html_path.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    finally:
        html_path.unlink(missing_ok=True)

    print(f"PDF gerado em {OUTPUT_PDF.relative_to(ROOT)} ({OUTPUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
