import api from "../../utils/api";

export const addAdmissionData = (admissionData) => {
  return api.post("/admission-data", admissionData);
};

export const getAdmissionDatas = (searchParams) => {
  return api.get("/admission-data", {
    params: {
      search: searchParams.search,
      page: searchParams.page,
      page_size: searchParams.pageSize,
    },
  });
};

export const deleteAdmissionData = (admissionDataId) => {
  return api.delete(`/admission-data/${admissionDataId}`);
};

export const bulkDeleteAdmissionDatas = (admissionDataIds) => {
  return api.post("/admission-data/bulk-delete", {
    admission_data_ids: admissionDataIds,
  });
};

export const updateAdmissionData = (admissionDataId, admissionData) => {
  return api.put(`/admission-data/${admissionDataId}`, admissionData);
};

export const lockAdmissionData = (admissionDataId) => {
  return api.put(`/admission-data/lock/${admissionDataId}`);
};

export const unlockAdmissionData = (admissionDataId) => {
  return api.put(`/admission-data/unlock/${admissionDataId}`);
};

