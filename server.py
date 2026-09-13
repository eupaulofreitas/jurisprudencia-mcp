import json
import os
from typing import Any

import httpx
from mcp.server import MCPServer

SUPABASE_URL = os.environ["SUPABASE_URL"].rstrip("/")
SUPABASE_SERVICE_ROLE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]

BUSCAR_URL = f"{SUPABASE_URL}/functions/v1/buscar-jurisprudencia"
VERIFICAR_URL = f"{SUPABASE_URL}/functions/v1/verificar-citacao"

mcp = MCPServer(
    "Jurisprudência Paulo Freitas",
    instructions=(
        "Banco jurisprudencial somente leitura. "
        "Use buscar_jurisprudencia para localizar precedentes relevantes e "
        "verificar_citacao antes de tratar uma referência como existente. "
        "Nunca invente processo, relator, órgão julgador ou tese."
    ),
)


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {SUPABASE_SERVICE_ROLE_KEY}",
        "apikey": SUPABASE_SERVICE_ROLE_KEY,
        "Content-Type": "application/json",
    }


async def _post(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    timeout = httpx.Timeout(45.0, connect=15.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(url, headers=_headers(), json=payload)
        try:
            data = response.json()
        except Exception:
            data = {"raw": response.text}

        if response.status_code >= 400:
            raise RuntimeError(
                f"Backend jurisprudencial retornou HTTP {response.status_code}: "
                f"{json.dumps(data, ensure_ascii=False)}"
            )
        return data


@mcp.tool()
async def buscar_jurisprudencia(
    consulta: str,
    tribunal: str | None = None,
    limite: int = 10,
) -> dict[str, Any]:
    """Pesquisa jurisprudência no banco verificado usando busca textual + semântica."""
    consulta = consulta.strip()
    if not consulta:
        raise ValueError("A consulta não pode estar vazia.")

    limite = max(1, min(int(limite), 20))
    payload = {
        "consulta": consulta,
        "tribunal": tribunal.strip().upper() if tribunal else None,
        "limite": limite,
    }
    return await _post(BUSCAR_URL, payload)


@mcp.tool()
async def verificar_citacao(
    tribunal: str,
    referencia: str,
) -> dict[str, Any]:
    """Verifica se uma referência jurisprudencial existe no banco."""
    tribunal = tribunal.strip().upper()
    referencia = referencia.strip()
    if not tribunal:
        raise ValueError("O tribunal é obrigatório.")
    if not referencia:
        raise ValueError("A referência é obrigatória.")

    return await _post(
        VERIFICAR_URL,
        {"tribunal": tribunal, "referencia": referencia},
    )


@mcp.tool()
async def status_banco() -> dict[str, Any]:
    """Faz um teste simples de disponibilidade sem alterar o banco."""
    return {
        "status": "ok",
        "modo": "somente_leitura",
        "backend": "Supabase Edge Functions",
        "ferramentas": ["buscar_jurisprudencia", "verificar_citacao"],
    }


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=port,
        json_response=True,
        stateless_http=True,
    )
