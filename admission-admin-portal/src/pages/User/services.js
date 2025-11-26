import api from "../../utils/api";

export const addUser = (user) => {
  return api.post("/users", user);
};

export const getRoles = () => {
  return api.get("/roles");
};

export const getAllUsers = (searchParams) => {
  return api.get("/users", {
    params: {
      search: searchParams.search,
      page: searchParams.page,
      page_size: searchParams.pageSize,
    },
  });
};

export const lockUser = (userId) => {
  return api.patch(`/users/${userId}/lock`);
};

export const unlockUser = (userId) => {
  return api.patch(`/users/${userId}/unlock`);
};

export const bulkLockUsers = (userIds) => {
  return api.patch("/users/bulk-lock", {
    user_ids: userIds,
  });
};

export const bulkUnlockUsers = (userIds) => {
  return api.patch("/users/bulk-unlock", {
    user_ids: userIds,
  });
};

export const resetUserPassword = (userId) => {
  return api.patch(`/users/${userId}/reset-password`);
};

export const bulkResetPasswords = (userIds) => {
  return api.patch("/users/bulk-reset-passwords", {
    user_ids: userIds,
  });
};

export const deleteUser = (userId) => {
  return api.delete(`/users/${userId}`);
};

export const bulkDeleteUsers = (userIds) => {
  return api.post("/users/bulk-delete", {
    user_ids: userIds,
  });
};

export const updateUser = (userId, updatedData) => {
  return api.put(`/users/${userId}`, updatedData);
};
