# Motores — CLI, modelo e esforço de cada agent

Só estas combinações são permitidas (custo). Nunca use outro modelo nem outro esforço.

| CLI (`--agent`) | Modelo (`--model`) | Esforços permitidos |
|---|---|---|
| `antigravity` | `gemini-4-hydrogen` | low, medium, high |
| `codex` | `gpt-6-luna` | low, medium |
| `codex` | `gpt-6.1-terra` | low, medium, high |
| `codex` | `gpt-6.2-sol` | low, medium |
| `claude` | `claude-haiku-5-5` | low, medium, high |
| `claude` | `claude-opus-5-5` | low, medium |

## Escolha por agent

| Agent | No Orca (CLI · modelo · esforço) | Fora do Orca (`Agent` tool) |
|---|---|---|
| Generalista | `codex` · `gpt-6.1-terra` · medium | `opus` · low |
| Fiscal A | `codex` · `gpt-6-luna` · medium | `haiku` · medium |
| Fiscal B | `antigravity` · `gemini-4-hydrogen` · medium | `haiku` · high |
| Batedor | `claude` · `claude-haiku-5-5` · high | `haiku` · high |
| Arquiteto | `codex` · `gpt-6.1-terra` · high | `opus` · medium |
| Detetive | `claude` · `claude-opus-5-5` · medium | `opus` · medium |
| Analista | `codex` · `gpt-6.1-terra` · medium | `opus` · medium |
| Negócio | `antigravity` · `gemini-4-hydrogen` · high | `opus` · medium |
| Frontend | `claude` · `claude-haiku-5-5` · high | `haiku` · high |
| Perito | `codex` · `gpt-6.2-sol` · medium | `opus` · medium |

Fiscal com 1 instância (níveis médio/completo com poucos guias) → usa a linha Fiscal A cobrindo foco A+B.

**Pesquisa online:** só Negócio, Perito e o orquestrador pesquisam na internet (`contrato.md`). O briefing desses diz explicitamente que a busca está liberada; o dos demais diz para devolver dúvidas. Se a CLI escolhida não tiver acesso à web nesta máquina, use a linha "Fora do Orca" daquele agent (a `Agent` tool tem `WebSearch`/`WebFetch`). O Negócio fica no Antigravity porque a pesquisa é o centro do trabalho dele.

Motores diferentes de propósito: os dois Fiscais ficam independentes, e o Perito não confirma o próprio raciocínio de quem achou.

## Como detectar o Orca

Está no Orca quando a variável `ORCA_AGENT_SESSION_ID` existe e `orca orchestration run-current` responde. Senão, use a coluna "Fora do Orca".

## Disparo no Orca

Carregue a skill `orchestration` para o ciclo de supervisão (espera, leitura do resultado, perguntas). Para cada agent:

```bash
orca orchestration worker-start --worktree current \
  --agent <cli> --model <modelo> --effort <esforço> \
  --task-title "revisao: <agent>" --spec-file <arquivo-do-briefing> --json
```

- O briefing segue `fluxo.md` passo 4, com **caminhos absolutos** de `agents/contrato.md` e do arquivo do agent, e o diff salvo em arquivo no scratchpad.
- O briefing diz: somente leitura; não editar, não commitar; entregar o resultado no formato de `contrato.md`.
- Dispare todos em paralelo; o Perito só depois dos achados.

## Fallback

- CLI não instalada (`orca agent installed`) ou falha ao iniciar → use a linha "Fora do Orca" daquele agent, sem repetir o disparo.
- Fora do Orca → `Agent` tool com `model` e `effort` da tabela.
- Nunca troque por um modelo ou esforço fora da tabela de permitidos.
