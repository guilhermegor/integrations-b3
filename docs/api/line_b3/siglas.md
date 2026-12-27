# **Siglas**

As siglas da B3 usadas nos nomes de funções e campos. A referência é o
[LiNe - Manual Conceitual](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf), 24/07/2026; o guia é o
[Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026. Os exemplos são inventados.

> **Veja também:** [Sessão e regras](index.md)

---

| Sigla | Nome no manual | O que limita | Unidade | Exemplo | Referência |
|-------|----------------|--------------|---------|---------|------------|
| `lmt` | limite | o conjunto de limites de uma entidade | conforme a métrica | `account.fetch_lmt` | [cap. 5, p. 23](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=23) |
| `mkta` | mercado autorizado | em que mercados a entidade pode negociar; agrupa TMOC/TMOV e SPCI/SPVI | o limite de cada métrica | autorizar o grupo 70 | [cap. 4, p. 20](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=20) |
| `spxi`: `spci`, `spvi` | saldo potencial de venda ou compra por instrumento | o saldo diário comprado e vendido de um instrumento | contratos (derivativos) ou financeiro (ações e renda fixa privada); nas opções, o cálculo considera o delta: BM&F, quantidade e delta; Bovespa, em R$, quantidade, preço do ativo objeto e delta, p. 24 | `spci: 20` | [cap. 5.1.1, p. 23](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=23) |
| `tmox`: `tmoc`, `tmov` | tamanho máximo de oferta de compra e venda | a quantidade máxima de uma ordem | financeiro (renda variável e fixa) ou quantidade (derivativos), p. 33; nas opções, com o delta de D-1 em módulo: BM&F, em quantidade: quantidade × \|delta\|, p. 36; Bovespa, em R$: quantidade × \|delta\| × preço do ativo objeto em D-1 × M1 × M2 (multiplicadores da especificação do contrato), p. 35 | `tmoc: 20` | [cap. 5.1.2, p. 32](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=32) |
| `sdp` | saldo devedor potencial | o financeiro a liquidar em D+0, D+1 e D+2 | R$ | `sdp: 1000` | [cap. 5.1.3, p. 41](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=41) |
| `spvd` | saldo potencial de venda a descoberto | o financeiro de venda a descoberto | R$ | `spvd: 1000` | [cap. 5.1.4, p. 54](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=54) |
| `sfd` | saldo financeiro de day trade | a perda em day trade | R$ | `sfd: 1000` | [cap. 5.1.5, p. 69](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=69) |
| `std` | saldo de operações a termo por documento | a quantidade comprada e vendida em termo de ações | quantidade | `stdBroker: 20` | [cap. 5.1.6, p. 78](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=78) |
| `rmkt` | medida de risco | o aumento de risco dos negócios e ofertas do dia sobre a carteira de abertura | financeiro | `rmkt: 1000` | [cap. 5.1.7, p. 80](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=80) |
| `rmktn` | medida de risco para negócios (risco realizado) | o mesmo, só com os negócios executados | financeiro | `rmktn: 1000` | [cap. 5.1.8, p. 106](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=106) |
| `brpx`: `brpc`, `brpv` | banda de rejeição por preço de compra e venda | a distância do preço da oferta ao último negócio ou ao ajuste | percentual | `brpc: 30` | [cap. 5.1.9, p. 121](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=121) |
| `irmkt` | medida de risco em modo protegido | quanto o risco pode aumentar com uma ordem enviada em modo protegido; reduzir uma posição pode aumentar o risco da carteira | financeiro | `irmkt: 1000` | [cap. 5.1.13, p. 129](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=129) |
| `enty` | entidade | não é métrica: a conta, o comitente ou o operador ligado a um perfil | | `risk_profile.fetch_enty` | [guia, seção 5.7, p. 35](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf#page=35) |

## O que os documentos não definem com clareza

- **`rma`, `rmaBrk`:** o glossário do guia (p. 5 e 6) só as chama de "métrica RMA" e "RMA broker".
  O manual não usa a sigla. O pacote não supõe o que significam.
- **Sufixo `Cap`:** o glossário chama `sfdCap` de "métrica SFD bolsa", e o manual fala em limite
  `CAP B3` (p. 144). Não há definição campo a campo.
- **Sufixo `Carrying`:** o manual trata a conta de carregamento (*carrying*, p. 122), mas o guia não
  diz o que o campo com esse sufixo limita.
- **Sufixos `Profile` e `Aggregated`:** o glossário só repete o nome ("profile", "agregados").
- **`authorized`** (mercado autorizado): o glossário diz "compra, venda ou compra e venda", sem dizer
  que número é cada um.
