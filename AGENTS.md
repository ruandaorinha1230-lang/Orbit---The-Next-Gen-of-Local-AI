# Guia de contribuição

- Orbit é um assistente local para Linux; este repositório mantém seu núcleo
  Python e não habilita serviços remotos ou uma interface funcional.
- Use Python 3.12 e mantenha o runtime baseado na biblioteca padrão sempre que
  possível.
- Execute a suíte com `python -m pytest`.
- Escreva documentação e textos apresentados à pessoa usuária em português
  brasileiro; mantenha identificadores e mensagens de commit em inglês.
- Execute os testes em ambiente isolado e sem rede, áudio, GPU ou serviços
  externos.
- Arquivos com dados pessoais devem permanecer no modo `0600` e diretórios que
  os contêm no modo `0700`.
- Toda mutação exige confirmação explícita, inclusive quando a pessoa pediu a
  ação; estilo e preferências nunca alteram essa regra.
- Não adicione Edge TTS, voz em nuvem, pesquisa web ou Android. Até nova
  aprovação, `bench/` é a única exceção autorizada para experimentos com áudio
  ou modelos; mantenha qualquer experimento fora do runtime.
- Preserve `LICENSE` e `NOTICE.md`. Todo arquivo derivado da Aurora deve manter
  um cabeçalho de origem com o caminho upstream, a tag `v3.2.0-beta.7`, o commit
  `a2f581d4b3364b062fb22d87b525af5e164cc848` e SPDX `GPL-3.0-only`.
- Não adicione pesquisa web, Android, código de voz, UI funcional ou cliente
  Ollama sem aprovação explícita.
- O ambiente de destino documentado é Fedora 45, KDE Plasma 6.8 e Wayland; não
  declare compatibilidade verificada sem testar nesse ambiente.
