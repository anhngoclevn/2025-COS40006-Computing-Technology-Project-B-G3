import api from "../../utils/api"; // thay vì axios

export const loginApi = (credentials) => {
  return api.post("/auth/login", {
    ...credentials,
  });
};

export const fetchUserInfo = (token) => {
  return api.get("/auth/me", {
    headers: {
      Authorization: `Bearer ${token}`, // Tạm thời override header vì login xong mới có token
    },
  });
};
