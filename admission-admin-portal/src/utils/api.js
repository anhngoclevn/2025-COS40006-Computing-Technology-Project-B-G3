import axios from "axios";
import config from "../config";
import { loginSuccess, logout } from "../store/slices/authSlice";

let reduxStore;

export const injectStore = (store) => {
  reduxStore = store;
};

const api = axios.create({
  baseURL: config.API_BASE_URL,
  timeout: 10000,
});

let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
  failedQueue.forEach((prom) => {
    if (error) prom.reject(error);
    else prom.resolve(token);
  });
  failedQueue = [];
};

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("accessToken");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const refreshToken = localStorage.getItem("refreshToken");
      if (!refreshToken) {
        reduxStore?.dispatch(logout());
        return Promise.reject(error);
      }

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({
            resolve: (token) => {
              originalRequest.headers.Authorization = `Bearer ${token}`;
              resolve(api(originalRequest));
            },
            reject: (err) => reject(err),
          });
        });
      }

      isRefreshing = true;

      try {
        const response = await axios.post(`${config.API_BASE_URL}/auth/refresh-token`, {
          refresh_token: refreshToken, // đổi theo backend yêu cầu
        });

        const { access_token, refresh_token: newRefreshToken } = response.data;

        reduxStore?.dispatch(
          loginSuccess({
            accessToken: access_token,
            refreshToken: newRefreshToken,
            user: reduxStore?.getState().auth.user,
          })
        );

        localStorage.setItem("accessToken", access_token);
        localStorage.setItem("refreshToken", newRefreshToken);

        processQueue(null, access_token);

        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        return api(originalRequest);
      } catch (err) {
        processQueue(err, null);
        reduxStore?.dispatch(logout());
        return Promise.reject(err);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default api;
