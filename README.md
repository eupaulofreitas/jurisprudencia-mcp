# Jurisprudência Paulo Freitas — MCP somente leitura

Servidor MCP para permitir que o ChatGPT consulte o banco jurisprudencial no Supabase sem expor funções de escrita.

## Ferramentas
- `buscar_jurisprudencia(consulta, tribunal?, limite?)`
- `verificar_citacao(tribunal, referencia)`
- `status_banco()`

## Backend esperado
- Edge Function `buscar-jurisprudencia`
- Edge Function `verificar-citacao`

## Variáveis de ambiente
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `PORT`

Nunca publique a Service Role Key em GitHub ou em arquivos públicos.

## Executar localmente

```bash
python -m venv .venv
pip install -r requirements.txt
python server.py
```

Endpoint padrão: `http://localhost:8000/mcp`.

## Deploy
O pacote inclui `Dockerfile` e `render.yaml`. Hospede em um serviço compatível com Docker e use HTTPS. O ChatGPT conecta-se a MCP remoto, não diretamente ao localhost.

## Segurança
O MCP é somente leitura, mas antes de produção configure autenticação/controle de acesso compatível com o mecanismo aceito pelo ChatGPT no seu plano/workspace.

## Instrução sugerida para Projetos

> Antes de citar jurisprudência, consulte o app Jurisprudência Paulo Freitas. Para localizar precedentes, use `buscar_jurisprudencia`. Antes de inserir uma referência específica na peça, use `verificar_citacao`. Se a referência não for localizada/confirmada, não a apresente como precedente existente. Nunca complete número de processo, relator, órgão julgador, data ou tese por inferência.
