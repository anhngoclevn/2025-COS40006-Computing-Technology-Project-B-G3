import api from "../../utils/api";

export const getDashboardInfo = () => {
  return api.get("/conversation/dashboard");
};
