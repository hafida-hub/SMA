import { WS_BASE } from "./constants";
import { getStoredToken } from "./auth";

export type WsCloseHandler = (code: number, reason: string) => void;
export type WsErrorHandler = (message: string) => void;

export interface ManagedWebSocketOptions<T> {
  path: string;
  onMessage: (data: T) => void;
  onClose?: WsCloseHandler;
  onError?: WsErrorHandler;
}

export function buildWsUrl(path: string, token?: string | null): string {
  const resolvedToken = token ?? getStoredToken();
  const separator = path.includes("?") ? "&" : "?";
  return `${WS_BASE}${path}${separator}token=${encodeURIComponent(resolvedToken ?? "")}`;
}

export function createManagedWebSocket<T>(
  options: ManagedWebSocketOptions<T>,
): WebSocket {
  const ws = new WebSocket(buildWsUrl(options.path));

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data as string) as T;
      options.onMessage(data);
    } catch {
      options.onError?.("Réponse serveur invalide.");
    }
  };

  ws.onclose = (event) => {
    options.onClose?.(event.code, event.reason);
  };

  ws.onerror = () => {
    options.onError?.("Erreur de connexion WebSocket.");
  };

  return ws;
}

export function sendJson(ws: WebSocket, payload: unknown): void {
  if (ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(payload));
  }
}

export const WS_CLOSE_AUTH = 1008;

export function getWsCloseMessage(code: number): string {
  if (code === WS_CLOSE_AUTH) {
    return "Session expirée, veuillez vous reconnecter.";
  }
  return "Connexion interrompue. Veuillez recommencer la session.";
}
