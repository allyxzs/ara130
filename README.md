# ARA 130 · Hábitos de Estudo

![Demonstração do ARA 130](assets/demo.gif)

<img src="assets/logo.svg" width="120" alt="Logo do ARA 130">

> **Estudar um pouco todo dia vence estudar muito uma vez por mês.**

O ARA 130 é o agente de **hábitos de estudo** da família ARA: ele organiza sua
rotina semanal, agenda as **revisões espaçadas** de cada matéria (+1, +3, +7,
+14 e +30 dias) e acompanha sua **constância** num calendário de 5 semanas.
Tudo roda **na sua máquina**, só com a biblioteca padrão do Python — sem
conta, sem nuvem, sem telemetria.

![Interface do ARA 130](assets/print.png)

## O que ele faz

- **Rotina semanal** — blocos por dia/matéria/horário, carga por matéria e
  por dia, dias livres e **detecção de conflitos** de horário.
- **Revisão espaçada automática** — a partir do primeiro estudo de cada
  matéria na semana, agenda as cinco revisões clássicas da curva do
  esquecimento.
- **Constância** — sequência atual, melhor sequência e grade das últimas 5
  semanas a partir dos dias que você estudou.
- **Ambiente de estudo** — a UI sugere o ritual: bloco curto, horário fixo,
  revisão marcada antes de fechar o caderno.
- **UI verde-azulada com vidro e neon ciano** — calendário de constância como
  herói, montar a rotina no formulário e ver as revisões aparecerem.

![Gráfico de constância](assets/grafico.svg)

## Demonstração

```bash
./bin/ara130 demo
```

Saída real da demonstração (dados fictícios fixos, offline):

```text
ARA 130 · Hábitos de Estudo — demonstração (dados fictícios, offline)
Data de referência: 2026-12-16

Semana de 2026-12-14: 8 bloco(s), 485 min de estudo
Carga por matéria:
  - Programação: 165 min
  - Matemática: 120 min
  - Inglês: 90 min
  - Revisão geral: 60 min
  - História: 50 min
Dias com estudo: segunda, terça, quarta, quinta, sexta, sábado; livres: domingo
Sem conflitos de horário.
Próximas revisões espaçadas:
  - 2026-12-15 revisar Inglês (+1d do estudo de 2026-12-14)
  - 2026-12-15 revisar Matemática (+1d do estudo de 2026-12-14)
  - 2026-12-16 revisar História (+1d do estudo de 2026-12-15)
  - 2026-12-17 revisar Inglês (+3d do estudo de 2026-12-14)
  - 2026-12-17 revisar Matemática (+3d do estudo de 2026-12-14)
  - 2026-12-17 revisar Programação (+1d do estudo de 2026-12-16)
  - 2026-12-18 revisar História (+3d do estudo de 2026-12-15)
  - 2026-12-19 revisar Programação (+3d do estudo de 2026-12-16)

Constância até 2026-12-16: 18 dia(s) estudados, sequência atual de 3 dia(s), melhor sequência de 6 dia(s), 18 dia(s) nas últimas 5 semanas.
```

## Como rodar

Pré-requisito: Python 3.10 ou mais novo. Nada para instalar.

```bash
./bin/ara130 serve                      # UI + API em http://127.0.0.1:1300
./bin/ara130 planejar exemplo/rotina.json
./bin/ara130 grafico assets/grafico.svg
make check                              # testes + gráfico byte a byte + demo
```

## Formato da rotina

```json
{
  "dataInicio": "2026-12-14",
  "blocos": [
    { "dia": "seg", "materia": "Matemática", "inicio": "19:00", "duracaoMin": 60 }
  ],
  "registros": ["2026-12-14", "2026-12-15", "2026-12-16"]
}
```

`dataInicio` é a segunda-feira da semana (se cair em outro dia, o agente
recua até a segunda). `registros` são os dias já estudados, para a
constância.

## API local

Servidor só em `127.0.0.1:1300`:

| Rota | Método | O que faz |
| --- | --- | --- |
| `/` | GET | Interface web |
| `/api/health` | GET | `{"ok":true,"agente":"ara130","porta":1300}` |
| `/api/demo` | GET | Demonstração completa em JSON |
| `/api/planejar` | POST | Analisa `{"blocos":[...],"dataInicio":"..."}` |
| `/api/constancia` | POST | Sequências a partir de `{"registros":[...]}` |

## Testes

```bash
python3 -m unittest discover -s tests -v   # ou: make test
```

Cobrem carga/conflitos/revisões, constância e grade, demo e gráfico
determinísticos e o servidor (health/demo/POST/página/erro 400).

## Privacidade

Local e privado por desenho: o servidor escuta apenas em `127.0.0.1`, não há
CDN, fonte externa, telemetria nem qualquer chamada de rede.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
