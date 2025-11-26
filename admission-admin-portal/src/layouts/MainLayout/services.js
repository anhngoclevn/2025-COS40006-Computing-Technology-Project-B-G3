import api from "../../utils/api";

export const logoutApi = () => {
  return api.post("/auth/logout");
};

export const getNotifications = () => api.get("notifications/");


export const getNotificationById = (id) =>
  api.get(`notifications/${id}`);


export const markNotificationRead = (id) =>
  api.put(`notifications/${id}/read`);


export const markNotificationUnread = (id) =>
  api.put(`notifications/${id}/unread`);


export const deleteNotification = (id) =>
  api.delete(`notifications/${id}`);


export const streamNotifications = () =>
  new EventSource("http://127.0.0.1:5000/notifications/stream");