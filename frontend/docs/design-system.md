# AJR Refrigeração — Identidade Visual e Design System

**Projeto:** Painel Administrativo AJR Refrigeração
**Versão:** 1.0
**Status:** Especificação visual inicial aprovada para implementação
**Aplicação:** Front-End administrativo

---

# 1. Direção visual

## 1.1 Conceito

A identidade visual do painel administrativo deve transmitir:

- Profissionalismo e confiança.
- Organização e clareza.
- Tecnologia e modernidade.
- Precisão e eficiência.
- Facilidade de utilização no dia a dia.

A interface terá uma estética moderna, técnica e minimalista, evitando excesso de elementos decorativos.

## 1.2 Direção estética

- Interface predominantemente clara.
- Sidebar em azul-marinho.
- Conteúdo principal em fundo cinza-azulado muito claro.
- Cards brancos com bordas discretas.
- Azul como cor principal de interação.
- Ciano como cor secundária de destaque.
- Verde, amarelo, vermelho e azul para estados e situações operacionais.
- Ícones lineares e consistentes.
- Hierarquia visual clara e objetiva.

O painel deve priorizar legibilidade, produtividade e facilidade de navegação.

---

# 2. Paleta de cores

## 2.1 Cores principais

| Token | Hexadecimal | Aplicação |
|---|---|---|
| Primary 900 | #102A43 | Sidebar e elementos de maior destaque |
| Primary 800 | #163B5C | Hover da navegação |
| Primary 700 | #1769AA | Botões principais e links |
| Primary 600 | #2185C5 | Interações e destaques |
| Primary 100 | #E6F2FA | Fundos de destaque |
| Primary 50 | #F1F7FC | Superfícies azuis suaves |
| Accent | #20B8CC | Detalhes e indicadores secundários |

## 2.2 Cores neutras

| Token | Hexadecimal | Aplicação |
|---|---|---|
| Background | #F3F6FA | Fundo geral do painel |
| Surface | #FFFFFF | Cards, formulários e modais |
| Surface Secondary | #F8FAFC | Áreas secundárias |
| Text Primary | #172B3A | Títulos e conteúdo principal |
| Text Secondary | #526477 | Textos auxiliares |
| Text Muted | #8291A2 | Placeholders e informações discretas |
| Border | #E2E8F0 | Bordas e divisores |
| Border Strong | #CBD5E1 | Bordas de maior contraste |
| White | #FFFFFF | Texto sobre fundos escuros |

## 2.3 Cores semânticas

| Estado | Cor | Fundo suave |
|---|---|---|
| Success | #16865B | #E8F6EF |
| Warning | #B7791F | #FFF6E5 |
| Danger | #C53030 | #FDECEC |
| Info | #1769AA | #EAF3FB |
| Neutral | #64748B | #F1F5F9 |

As cores semânticas serão utilizadas em alertas, badges, notificações e estados operacionais.

## 2.4 Mapeamento de status

### Solicitações
- Pendente: Warning.
- Em análise: Info.
- Convertida: Success.
- Rejeitada: Danger.

### Orçamentos
- Rascunho: Neutral.
- Enviado: Info.
- Aprovado: Success.
- Rejeitado: Danger.
- Expirado: Warning.

### Ordens de serviço
- Aberta: Info.
- Agendada: Info.
- Em andamento: Primary.
- Aguardando aprovação: Warning.
- Aguardando peças: Warning.
- Concluída: Success.
- Cancelada: Danger.

### Agendamentos
- Agendado: Info.
- Concluído: Success.
- Cancelado: Danger.
- Reagendado: Warning.

Não utilizar somente cores para comunicar estados. Os badges devem sempre apresentar texto ou outro indicador compreensível.

---

# 3. Tipografia

## 3.1 Família tipográfica

Família principal: **Inter**.

Fallback:
`Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`.

A tipografia deve priorizar leitura confortável e boa hierarquia entre títulos, informações e dados operacionais.

## 3.2 Escala tipográfica

| Elemento | Tamanho | Peso |
|---|---:|---:|
| Título da página | 28px | 700 |
| Título de seção | 20px | 600 |
| Título de card | 16px | 600 |
| Subtítulo | 14px | 500 |
| Texto padrão | 14px | 400 |
| Texto auxiliar | 12px | 400 |
| Labels | 13px | 500 |
| Números de indicadores | 28px | 700 |

## 3.3 Regras

- Títulos curtos e objetivos.
- Evitar textos inteiros em caixa alta.
- Utilizar pesos tipográficos para estabelecer hierarquia.
- Informações auxiliares devem ter contraste suficiente.
- Valores financeiros e indicadores devem utilizar números tabulares quando possível.

---

# 4. Espaçamentos

Utilizar escala baseada em múltiplos de 4px.

| Token | Valor |
|---|---:|
| space-1 | 4px |
| space-2 | 8px |
| space-3 | 12px |
| space-4 | 16px |
| space-5 | 20px |
| space-6 | 24px |
| space-8 | 32px |
| space-10 | 40px |
| space-12 | 48px |
| space-16 | 64px |

## 4.1 Aplicações

- Entre ícone e texto: 8px.
- Entre campos de formulário: 16px.
- Entre elementos relacionados: 12px.
- Entre seções: 24px a 32px.
- Padding interno dos cards: 20px a 24px.
- Padding principal das páginas: 24px a 32px.

Evitar espaçamentos arbitrários quando um token existente atender à necessidade.

---

# 5. Bordas, raios e sombras

## 5.1 Border radius

| Token | Valor | Aplicação |
|---|---:|---|
| radius-sm | 6px | Badges e pequenos controles |
| radius-md | 8px | Inputs e botões |
| radius-lg | 12px | Cards e painéis |
| radius-xl | 16px | Modais e superfícies especiais |
| radius-full | 9999px | Avatares e elementos circulares |

## 5.2 Bordas

- Padrão: 1px solid #E2E8F0.
- Destaque: 1px solid #CBD5E1.
- Foco: contorno visível em azul.
- Evitar bordas escuras em superfícies comuns.

## 5.3 Sombras

| Token | Aplicação |
|---|---|
| shadow-sm | Controles e cards discretos |
| shadow-md | Dropdowns e elementos flutuantes |
| shadow-lg | Modais e sobreposições |

As sombras devem ser suaves e discretas. A separação entre superfícies deve ocorrer principalmente por contraste de fundo e bordas.

---

# 6. Componentes reutilizáveis

Os componentes devem ser desenvolvidos de forma reutilizável, com propriedades tipadas e responsabilidades bem definidas.

## 6.1 Botões

Variantes:

- Primary: ação principal.
- Secondary: ação alternativa.
- Outline: ação secundária com borda.
- Ghost: ações discretas.
- Danger: ações destrutivas.
- Icon: ações representadas somente por ícones.

Tamanhos:

- Small: 32px de altura.
- Medium: 40px de altura.
- Large: 44px de altura.

Estados obrigatórios:

- Default.
- Hover.
- Focus.
- Active.
- Disabled.
- Loading.

Regras:
- Texto objetivo.
- Ícones opcionais.
- Área clicável confortável.
- Ações destrutivas devem apresentar identificação clara.

## 6.2 Inputs

Tipos previstos:

- Text.
- Email.
- Password.
- Tel.
- Number.
- Date.
- DateTime.
- Search.
- Textarea.
- Select.

Estados:

- Default.
- Focus.
- Error.
- Disabled.
- Read-only.

Regras:
- Labels sempre visíveis.
- Placeholder apenas como exemplo.
- Mensagens de validação próximas ao campo.
- Indicação visual de campos obrigatórios.
- Máscaras somente quando necessárias.
- Não depender exclusivamente de placeholder para identificar campos.

## 6.3 Cards

Variantes:

- Default.
- Metric.
- Summary.
- Interactive.
- Status.

Características:
- Fundo branco.
- Borda discreta.
- Radius de 12px.
- Padding entre 20px e 24px.
- Hierarquia clara de conteúdo.

Cards de indicadores devem apresentar:
- Título.
- Valor principal.
- Descrição complementar.
- Ícone opcional.
- Variação percentual somente quando houver dados comparativos reais.

## 6.4 Tabelas

Características:
- Cabeçalho com fundo neutro.
- Linhas organizadas e legíveis.
- Separadores discretos.
- Ações por registro.
- Badges de status.
- Paginação.
- Ordenação quando aplicável.
- Filtros e busca quando necessários.

Estados:
- Loading.
- Empty.
- Error.
- Success.

Em telas menores, utilizar rolagem horizontal ou uma apresentação adaptada, sem esconder informações essenciais.

## 6.5 Modais e diálogos

Utilização:
- Confirmação de ações.
- Formulários curtos.
- Visualização de informações.
- Operações que exigem atenção do administrador.

Características:
- Fundo sobreposto.
- Superfície branca.
- Radius de 16px.
- Cabeçalho com título e botão de fechar.
- Área de conteúdo organizada.
- Rodapé com ações.

Formulários extensos devem preferencialmente utilizar páginas próprias.

## 6.6 Badges

Utilizados para:
- Status.
- Classificações.
- Indicadores de situação.

Características:
- Texto curto.
- Fundo semântico suave.
- Texto com contraste adequado.
- Formato arredondado.

## 6.7 Feedback visual

Componentes previstos:
- Toasts.
- Alertas.
- Skeletons.
- Loaders.
- Estados vazios.
- Mensagens de erro.
- Confirmações de sucesso.

Mensagens devem explicar o que aconteceu e, quando possível, indicar como resolver.

---

# 7. Layout administrativo

## 7.1 Estrutura geral

O painel será organizado em três áreas:

1. Sidebar: navegação principal.
2. Header: identificação da página e ações globais.
3. Main Content: conteúdo da tela selecionada.

## 7.2 Sidebar

Características:
- Fundo Primary 900 (#102A43).
- Texto branco e azul-acinzentado.
- Ícones Lucide.
- Item ativo com fundo azul mais claro e indicador visual.
- Logo ou identificação AJR Refrigeração no topo.
- Área inferior reservada para informações do administrador e logout.

Navegação prevista:

- Dashboard.
- Solicitações.
- Clientes.
- Equipamentos.
- Orçamentos.
- Ordens de serviço.
- Agenda.
- Histórico de manutenção.
- Configurações.

A navegação deve apresentar ícones consistentes e rótulos claros.

## 7.3 Header

Deve conter:
- Título ou identificação da página.
- Breadcrumb quando necessário.
- Ações contextuais.
- Informações do administrador.
- Acesso a notificações quando implementadas.

O header não deve acumular elementos sem utilidade operacional.

## 7.4 Área principal

- Fundo #F3F6FA.
- Conteúdo organizado por seções.
- Largura flexível.
- Espaçamento consistente.
- Cards e tabelas alinhados.
- Títulos e ações no início da página.

---

# 8. Responsividade

O painel será desenvolvido para desktop, tablet e dispositivos móveis.

## 8.1 Breakpoints de referência

| Dispositivo | Largura |
|---|---:|
| Mobile | Até 639px |
| Tablet | 640px a 1023px |
| Desktop | A partir de 1024px |
| Wide Desktop | A partir de 1440px |

## 8.2 Comportamento

### Desktop
- Sidebar fixa.
- Header horizontal.
- Conteúdo com múltiplas colunas quando apropriado.
- Tabelas completas.

### Tablet
- Sidebar recolhível.
- Cards reorganizados.
- Ajuste de espaçamentos.
- Tabelas adaptadas.

### Mobile
- Navegação compacta.
- Sidebar transformada em menu lateral ou drawer.
- Cards em coluna.
- Formulários em uma coluna.
- Botões com área de toque adequada.
- Tabelas com rolagem ou visualização adaptada.

A responsividade deve preservar as funcionalidades, não apenas reduzir dimensões.

---

# 9. Formulários e validação

Padrão para formulários:

1. Título e descrição da operação.
2. Campos agrupados por assunto.
3. Labels e orientações.
4. Validação dos dados.
5. Mensagens de erro próximas aos campos.
6. Ações de salvar e cancelar.

Tecnologias previstas:
- React Hook Form.
- Zod.
- @hookform/resolvers.

Regras:
- Validar no Front-End para orientar o usuário.
- Validar novamente no Back-End.
- Não confiar exclusivamente na validação do navegador.
- Preservar os dados preenchidos quando ocorrer um erro recuperável.
- Indicar carregamento durante operações assíncronas.
- Evitar envios duplicados.

---

# 10. Estados e interações

Toda tela que consulta ou altera dados da API deverá prever:

- Loading: carregamento.
- Success: operação concluída.
- Empty: ausência de registros.
- Error: falha na operação.
- Disabled: ação indisponível.
- Confirmation: confirmação de ações importantes.

A interface não deve apresentar dados fictícios como se fossem dados reais.

Quando não houver registros, apresentar uma mensagem contextual e, quando possível, uma ação para cadastrar ou iniciar o processo.

---

# 11. Acessibilidade e usabilidade

Diretrizes:

- Contraste adequado entre texto e fundo.
- Navegação por teclado.
- Foco visível.
- Labels associados aos campos.
- Botões com nomes acessíveis.
- Ícones decorativos sem prejudicar leitores de tela.
- Não utilizar somente cores para indicar estados.
- Áreas de interação confortáveis.
- Mensagens de erro compreensíveis.

---

# 12. Ícones e elementos gráficos

Biblioteca oficial: **Lucide React**.

Regras:
- Utilizar ícones da mesma biblioteca.
- Preferir traço consistente.
- Evitar misturar bibliotecas de ícones.
- Utilizar ícones com significado reconhecível.
- Evitar ícones meramente decorativos.

Tamanhos de referência:
- 16px: ações compactas.
- 18px: controles.
- 20px: navegação.
- 24px: destaques.

A marca AJR deve utilizar o logotipo oficial quando disponibilizado. Até lá, a identificação textual AJR Refrigeração será utilizada sem inventar um símbolo definitivo.

---

# 13. Animações e transições

As animações devem ser sutis e funcionais.

Referências:
- Hover: 150ms.
- Transições comuns: 200ms.
- Abertura de modal e drawer: 200ms a 250ms.

Evitar:
- Animações excessivas.
- Transições longas.
- Movimentos que prejudiquem a produtividade.

Respeitar a preferência `prefers-reduced-motion`.

---

# 14. Arquitetura de estilos

A implementação utilizará:

- Tailwind CSS 4 para estilização.
- CSS global para tokens e regras fundamentais.
- Variáveis CSS para cores, tipografia, espaçamentos, raios e sombras.
- Componentes reutilizáveis para elementos de interface.
- Estilos específicos dentro das respectivas seções quando necessário.

Os tokens definidos neste documento serão a fonte de verdade para os estilos.

Não criar valores visuais arbitrários quando já existir um token adequado.

---

# 15. Organização dos componentes e telas

Cada tela será organizada por seções independentes.

Cada seção deverá possuir, conforme sua necessidade:

- `components/`: componentes visuais específicos.
- `hooks/`: lógica e comportamento.
- `styles/`: estilos específicos.
- `index.tsx`: composição e exportação da seção.

Exemplo:

```text
pages/
└── admin/
    └── login/
        ├── sections/
        │   └── login-form/
        │       ├── components/
        │       ├── hooks/
        │       ├── styles/
        │       └── index.tsx
        └── index.tsx
```
