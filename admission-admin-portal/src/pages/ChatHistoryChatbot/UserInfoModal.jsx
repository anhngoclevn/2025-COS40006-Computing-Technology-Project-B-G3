import React from "react";
import { Modal, Button } from "antd";

export default function UserInfoModal({ open, onClose, user }) {
  return (
    <Modal
      open={open}
      title="Thông tin người dùng"
      footer={[<Button key="close" type="primary" onClick={onClose}>Đóng</Button>]}
      onCancel={onClose}
    >
      <p><b>Tên:</b> {user?.name || "Ẩn danh"}</p>
      <p><b>Số điện thoại:</b> {user?.phone || "Không có"}</p>
      <p><b>Email:</b> {user?.email || "Không có"}</p>
    </Modal>
  );
}
