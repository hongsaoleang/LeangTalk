import { WS_BASE } from "@/config.js";

function createSocket(url, handlers, onMessage) {
  let socket;
  let closedByUser = false;
  let reconnectAttempts = 0;
  let reconnectTimer = null;
  const maxDelay = 15000;

  function open() {
    socket = new WebSocket(url);
    socket.onopen = () => {
      reconnectAttempts = 0;
      handlers.onOpen?.();
    };
    socket.onclose = () => {
      handlers.onClose?.();
      if (!closedByUser) scheduleReconnect();
    };
    socket.onerror = (e) => handlers.onError?.(e);
    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage(data);
      } catch (err) {
        console.error("Invalid ws message", err);
      }
    };
  }

  function scheduleReconnect() {
    if (closedByUser) return;
    reconnectAttempts += 1;
    const delay = Math.min(maxDelay, 1000 * 2 ** reconnectAttempts);
    clearTimeout(reconnectTimer);
    reconnectTimer = setTimeout(open, delay);
  }

  open();

  return {
    socket: { get readyState() { return socket ? socket.readyState : 0; } },
    send: (payload) => {
      if (socket && socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify(payload));
    },
    sendVoice: (isActive) => {
      if (socket && socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify({ type: "voice", is_active: isActive }));
    },
    sendSignal: (signal, candidate, targetId) => {
      if (socket && socket.readyState === WebSocket.OPEN)
        socket.send(JSON.stringify({ type: "signal", signal, candidate, target_id: targetId }));
    },
    close: () => {
      closedByUser = true;
      clearTimeout(reconnectTimer);
      if (socket) socket.close();
    },
  };
}

export function openChatSocket(roomId, handlers = {}) {
  const token = localStorage.getItem("access_token");
  const url = `${WS_BASE}/ws/chat/${roomId}/?token=${encodeURIComponent(token || "")}`;
  const onMessage = (data) => {
    if (data.type === "message") handlers.onMessage?.(data);
    else if (data.type === "signal") handlers.onSignal?.(data);
    else if (data.type === "presence") handlers.onPresence?.(data);
    else if (data.type === "typing") handlers.onTyping?.(data);
    else if (data.type === "read") handlers.onRead?.(data);
    else if (data.type === "voice") handlers.onVoice?.(data);
    else if (data.type === "edit") handlers.onEdit?.(data);
    else if (data.type === "delete") handlers.onDelete?.(data);
    else if (data.type === "reaction") handlers.onReaction?.(data);
  };
  return createSocket(url, handlers, onMessage);
}

export function openNotificationSocket(handlers = {}) {
  const token = localStorage.getItem("access_token");
  const url = `${WS_BASE}/ws/notifications/?token=${encodeURIComponent(token || "")}`;
  const onMessage = (data) => handlers.onNotification?.(data);
  return createSocket(url, handlers, onMessage);
}
