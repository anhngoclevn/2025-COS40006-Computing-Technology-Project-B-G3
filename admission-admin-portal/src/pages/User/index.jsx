import { useEffect, useState, useCallback } from "react";
import { Typography, Divider, message } from "antd";
import Loading from "../../components/Loading";
import UserList from "./List";
import UserFormModal from "./Form";
import { addUser, getAllUsers, lockUser, unlockUser, bulkLockUsers, bulkUnlockUsers, resetUserPassword, bulkResetPasswords, deleteUser, bulkDeleteUsers, updateUser } from "./services";

const { Title } = Typography;

export default function QuanLyNguoiDung() {
  const [users, setUsers] = useState([]);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);
  const [total, setTotal] = useState(0);
  const [searchKeyword, setSearchKeyword] = useState("");
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingUser, setEditingUser] = useState(null);

  const fetchUsers = useCallback(() => {
    setLoading(true);
    const params = { page, pageSize };
    if (searchKeyword) params.search = searchKeyword;

    getAllUsers(params)
      .then((res) => {
        setUsers(res.data.users || []);
        setTotal(res.data.total || 0);
      })
      .catch((error) => {
        console.error("Error fetching users:", error);
        message.error("Lấy danh sách người dùng thất bại");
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
    fetchUsers();
  }, [fetchUsers]);

  const handleSearch = (keyword) => {
    setSearchKeyword(keyword);
  };

  const handleLock = async (user) => {
    try {
      await lockUser(user.id);
      message.success(`${user.username} đã bị khóa`);
      fetchUsers(); // Cập nhật lại danh sách
    } catch (error) {
      console.error("Lỗi khi khóa người dùng:", error);
      message.error(`Không thể khóa ${user.username}`);
    }
  };

  const handleUnlock = async (user) => {
    try {
      await unlockUser(user.id);
      message.success(`${user.username} đã được mở khóa`);
      fetchUsers(); // Cập nhật lại danh sách
    } catch (error) {
      console.error("Lỗi khi mở khóa người dùng:", error);
      message.error(`Không thể mở khóa ${user.username}`);
    }
  };

  const handleResetPassword = async (user) => {
    try {
      await resetUserPassword(user.id);
      message.success(`Đã đặt lại mật khẩu cho ${user.username}`);
    } catch (error) {
      console.error("Lỗi khi đặt lại mật khẩu:", error);
      message.error(`Không thể đặt lại mật khẩu cho ${user.username}`);
    }
  };

  const handleDelete = async (user) => {
    try {
      await deleteUser(user.id);
      message.success(`Đã xóa ${user.username}`);
      fetchUsers();
    } catch (error) {
      console.error("Lỗi khi xóa người dùng:", error);
      message.error(`Không thể xóa ${user.username}`);
    }
  };

  const handleBulkLock = async (selectedUsers) => {
    const userIds = selectedUsers.map((user) => user.id);
    try {
      await bulkLockUsers(userIds);
      message.success(`Đã khóa ${userIds.length} người dùng`);
      fetchUsers();
    } catch (error) {
      console.error("Lỗi khi khóa nhiều người dùng:", error);
      message.error("Không thể khóa nhiều người dùng");
    }
  };

  const handleBulkUnlock = async (selectedUsers) => {
    const userIds = selectedUsers.map((user) => user.id);
    try {
      await bulkUnlockUsers(userIds);
      message.success(`Đã mở khóa ${userIds.length} người dùng`);
      fetchUsers();
    } catch (error) {
      console.error("Lỗi khi mở khóa nhiều người dùng:", error);
      message.error("Không thể mở khóa nhiều người dùng");
    }
  };

  const handleBulkReset = async (selectedUsers) => {
    const userIds = selectedUsers.map((user) => user.id);
    try {
      await bulkResetPasswords(userIds);
      message.success(`Đã reset mật khẩu cho ${userIds.length} người dùng`);
      fetchUsers(); // Nếu cần load lại dữ liệu
    } catch (error) {
      console.error("Lỗi khi reset mật khẩu hàng loạt:", error);
      message.error("Không thể reset mật khẩu cho các người dùng đã chọn");
    }
  };

  const handleBulkDelete = async (selectedUsers) => {
    const userIds = selectedUsers.map((user) => user.id);
    try {
      await bulkDeleteUsers(userIds);
      message.success(`Đã xóa ${userIds.length} người dùng`);
      fetchUsers();
    } catch (error) {
      console.error("Lỗi khi xóa hàng loạt người dùng:", error);
      message.error("Không thể xóa các người dùng đã chọn");
    }
  };

  const handleCreateUser = () => {
    setEditingUser(null);
    setShowModal(true);
  };

  const handleEditUser = (user) => {
    setEditingUser(user);
    setShowModal(true);
  };

  const handleSubmitUser = async (newUser) => {
    if (editingUser) {
      try {
        await updateUser(editingUser.id, newUser);
        message.success("Cập nhật user thành công");
        fetchUsers();
        setShowModal(false); // Chỉ đóng modal sau khi tạo thành công
        setEditingUser(null);
        return true; // trả về true để form biết có nên rết form hay không
      } catch (error) {
        console.error("Error updating user info:", error);
        message.error("Cập nhật thông in user thất bại");
      }
    } else {
      try {
        await addUser(newUser);
        message.success("Tạo user thành công");
        fetchUsers();
        setShowModal(false); // Chỉ đóng modal sau khi tạo thành công
        setEditingUser(null);
        return true;
      } catch (error) {
        console.error("Error creating user:", error);
        message.error("Tạo user thất bại");
      }
    }
  };

  return (
    <>
      <Title level={3}>Quản lý người dùng</Title>
      <Divider />
      <Loading loading={loading}>
        <UserList
          data={users}
          total={total}
          page={page}
          pageSize={pageSize}
          onPageChange={handlePageChange}
          onPageSizeChange={handlePageSizeChange}
          onLock={handleLock}
          onUnlock={handleUnlock}
          onResetPassword={handleResetPassword}
          onDelete={handleDelete}
          onBulkDelete={handleBulkDelete}
          onBulkReset={handleBulkReset}
          onBulkLock={handleBulkLock}
          onBulkUnlock={handleBulkUnlock}
          onCreate={handleCreateUser}
          onSearch={handleSearch}
          onEdit={handleEditUser}
        />
      </Loading>

      <UserFormModal open={showModal} onCancel={() => setShowModal(false)} onSubmit={handleSubmitUser} initialValues={editingUser} />
    </>
  );
}
