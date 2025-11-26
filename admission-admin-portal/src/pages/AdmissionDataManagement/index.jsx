import { useState, useEffect, useCallback } from "react";
import {Typography, Divider, message } from "antd";
import Loading from "../../components/Loading";
import { updateAdmissionData, bulkDeleteAdmissionDatas, deleteAdmissionData, addAdmissionData, getAdmissionDatas, lockAdmissionData,unlockAdmissionData } from "./services";
import AdmissionDataList from "./List";
import AdmissionDataForm from "./Form";

const { Title } = Typography;

export default function AdmissionDataManagement() {
  const [admissionDatas, setAdmissionDatas] = useState([]);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);
  const [total, setTotal] = useState(0);
  const [searchKeyword, setSearchKeyword] = useState("");
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingAdmissionData, setEditingAdmissionData] = useState(null);

  const fetchAdmissionDatas = useCallback(() => {
      setLoading(true);
      const params = { page, pageSize };
      if (searchKeyword) params.search = searchKeyword;
  
      getAdmissionDatas(params)
        .then((res) => {
          setAdmissionDatas(res.data["admission-datas"] || []);
          setTotal(res.data.total || 0);
        })
        .catch((error) => {
          console.error("Error fetching admission datas:", error);
          message.error("Lấy danh sách thông tin tuyển sinh thất bại");
        })
        .finally(() => setLoading(false));
    }, [searchKeyword, page, pageSize]);
  
    const handlePageChange = (newPage) => {
      setPage(newPage);
    };
  
    const handlePageSizeChange = (current, newSize) => {
      setPageSize(newSize);
    };
  
    useEffect(() => {
      fetchAdmissionDatas();
    }, [fetchAdmissionDatas]);
  
    const handleSearch = (keyword) => {
      setSearchKeyword(keyword);
    };
  
    const handleDelete = async (admissionData) => {
      try {
        await deleteAdmissionData(admissionData.id);
        message.success(`Đã xóa ${admissionData.category}`);
        fetchAdmissionDatas();
      } catch (error) {
        console.error("Lỗi khi xóa thông tin tuyển sinh:", error);
        message.error(`Không thể xóa ${admissionData.category}`);
      }
    };
  
    const handleBulkDelete = async (selectedAdmissionDatas) => {
      const admissionDataIds = selectedAdmissionDatas.map((admissionData) => admissionData.id);
      try {
        await bulkDeleteAdmissionDatas(admissionDataIds);
        message.success(`Đã xóa ${admissionDataIds.length} thông tin tuyển sinh`);
        fetchAdmissionDatas();
      } catch (error) {
        console.error("Lỗi khi xóa hàng loạt thông tin tuyển sinh:", error);
        message.error("Không thể xóa các thông tin tuyển sinh đã chọn");
      }
    };
  
    const handleCreateAdmissionData = () => {
      setEditingAdmissionData(null);
      setShowModal(true);
    };
  
    const handleEditAdmissionData = (AdmissionData) => {
      setEditingAdmissionData(AdmissionData);
      setShowModal(true);
    };
  
    const handleSubmitAdmissionData = async (newAdmissionData) => {
      if (editingAdmissionData) {
        try {
          await updateAdmissionData(editingAdmissionData.id, newAdmissionData);
          message.success("Cập nhật thông tin tuyển sinh thành công");
          fetchAdmissionDatas();
          setShowModal(false); // Chỉ đóng modal sau khi tạo thành công
          setEditingAdmissionData(null);
          return true; // trả về true để form biết có nên rết form hay không
        } catch (error) {
          console.error("Error updating admission data info:", error);
          message.error("Cập nhật thông tin tuyển sinh thất bại");
        }
      } else {
        try {
          await addAdmissionData(newAdmissionData);
          message.success("Tạo thông tin tuyển sinh thành công");
          fetchAdmissionDatas();
          setShowModal(false); // Chỉ đóng modal sau khi tạo thành công
          setEditingAdmissionData(null);
          return true;
        } catch (error) {
          console.error("Error creating admission data:", error);
          message.error("Tạo thông tin tuyển sinh thất bại");
        }
      }
    };
      const handleToggleActive = async (admissionData) => {
        try {
          if (admissionData.is_active) {
            await lockAdmissionData(admissionData.id);
            message.success(`Đã khóa ${admissionData.category}`);
          } else {
            await unlockAdmissionData(admissionData.id);
            message.success(`Đã mở khóa ${admissionData.category}`);
          }
          fetchAdmissionDatas();
        } catch (error) {
          console.error("Lỗi khi thay đổi trạng thái:", error);
          message.error("Không thể thay đổi trạng thái dữ liệu");
        }
      };


  return (
      <>
        <Title level={3}>Quản lý thông tin tuyển sinh</Title>
        <Divider />
        <Loading loading={loading}>
          <AdmissionDataList
            data={admissionDatas}
            total={total}
            page={page}
            pageSize={pageSize}
            onPageChange={handlePageChange}
            onPageSizeChange={handlePageSizeChange}
            onDelete={handleDelete}
            onBulkDelete={handleBulkDelete}
            onCreate={handleCreateAdmissionData}
            onSearch={handleSearch}
            onEdit={handleEditAdmissionData}
            onToggleActive={handleToggleActive}

          />
        </Loading>
  
        <AdmissionDataForm open={showModal} onCancel={() => setShowModal(false)} onSubmit={handleSubmitAdmissionData} initialValues={editingAdmissionData} />
      </>
    );
}
