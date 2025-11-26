import api from "../../utils/api";

export const changePassword = (currentPassword, newPassword, confirmPassword) => {
  return api.post("/auth/change-password", {
    current_password: currentPassword,
    new_password: newPassword,
    confirm_password: confirmPassword,
  });
};
