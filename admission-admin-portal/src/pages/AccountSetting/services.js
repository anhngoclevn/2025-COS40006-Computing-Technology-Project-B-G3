import api from "../../utils/api";

export const updateAccountInfo = (updatedData) => {
  return api.put("/auth/me", updatedData);
};
