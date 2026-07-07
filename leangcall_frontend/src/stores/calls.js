import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api from "@/services/api";

export const useCallsStore = defineStore("calls", () => {
  const activeCall = ref(null);
  const incomingCall = ref(null);
  const history = ref([]);
  const loading = ref(false);

  async function initiateCall(receiverId, callType = "video") {
    const response = await api.post("/calls/initiate/", {
      receiver: receiverId,
      call_type: callType,
    });
    activeCall.value = response.data;
    return response.data;
  }

  async function acceptCall(callId) {
    const response = await api.post(`/calls/${callId}/accept/`);
    activeCall.value = response.data;
    incomingCall.value = null;
    return response.data;
  }

  async function rejectCall(callId) {
    await api.post(`/calls/${callId}/reject/`);
    incomingCall.value = null;
  }

  async function endCall(callId) {
    if (!callId) return;
    try {
      await api.post(`/calls/${callId}/end/`);
    } catch (err) {
      console.error("Failed to end call", err);
    }
    activeCall.value = null;
  }

  async function fetchHistory() {
    loading.value = true;
    try {
      const response = await api.get("/calls/history/");
      history.value = response.data;
    } catch (err) {
      console.error("Failed to load call history", err);
    } finally {
      loading.value = false;
    }
  }

  function setIncomingCall(call) {
    incomingCall.value = call;
  }

  function clearIncomingCall() {
    incomingCall.value = null;
  }

  function clearActiveCall() {
    activeCall.value = null;
  }

  return {
    activeCall,
    incomingCall,
    history,
    loading,
    initiateCall,
    acceptCall,
    rejectCall,
    endCall,
    fetchHistory,
    setIncomingCall,
    clearIncomingCall,
    clearActiveCall,
  };
});
