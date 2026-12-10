# Instruções para o Copilot

Leia também `AGENTS.md` antes de alterar o projeto. Mantenha a documentação em
português brasileiro e use inglês para identificadores e mensagens de commit.
Preserve os avisos de origem e a licença GPL-3.0 dos módulos derivados da Aurora.

Orbit é um assistente local para Linux. Execute os testes com `python -m pytest`;
dados pessoais devem ser gravados em arquivos `0600` dentro de diretórios `0700`.
Toda ação que altere dados ou estado exige confirmação explícita, mesmo quando
solicitada pela pessoa; preferências de estilo nunca podem mudar permissões ou
regras de segurança.

Não adicione Edge TTS, voz em nuvem, pesquisa web ou Android. Até nova aprovação,
`bench/` é a única exceção autorizada para experimentos com áudio ou modelos; não
inclua esses experimentos no runtime. Os testes não devem depender de rede, áudio,
GPU ou serviços externos.
