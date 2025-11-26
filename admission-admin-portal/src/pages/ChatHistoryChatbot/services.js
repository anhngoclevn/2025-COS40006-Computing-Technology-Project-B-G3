import api from "../../utils/api";

export const getConversations = () => api.get("/conversation/conversations");

export const getConversationById = (id) =>
  api.get(`/conversation/conversations/${id}`);

export const deleteConversation = (id) =>
  api.delete(`/conversation/conversations/${id}`);
