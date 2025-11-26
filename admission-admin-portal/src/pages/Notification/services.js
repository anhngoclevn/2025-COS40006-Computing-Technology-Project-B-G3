import api from "../../utils/api";

export const getNotifications = () => api.get("/notifications");

export const markNotificationRead = (id) => api.put(`/notifications/${id}/read`);

export const markNotificationUnread = (id) => api.put(`/notifications/${id}/unread`);

export const deleteNotification = (id) => api.delete(`/notifications/${id}`);

