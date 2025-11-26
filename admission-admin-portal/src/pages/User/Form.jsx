import { Modal, Form, Input, Select } from "antd";
import { useState, useEffect } from "react";
import { getRoles } from "./services";

export default function UserFormModal({ open, onCancel, onSubmit, initialValues }) {
  const [roles, setRoles] = useState([]);
  const [form] = Form.useForm();

  useEffect(() => {
    if (open && initialValues) {
      form.setFieldsValue(initialValues);
    }
  }, [initialValues, open, form]);

  useEffect(() => {
    const fetchRoles = async () => {
      try {
        const response = await getRoles();
        setRoles(response.data.roles || []);
      } catch (error) {
        console.error("Failed to fetch roles:", error);
      }
    };

    fetchRoles();
  }, []);

  const handleOk = async () => {
    try {
      const values = await form.validateFields();

      if (initialValues?.id) {
        values.id = initialValues.id;
      }
      const success = await onSubmit(values); // chờ onSubmit trả kết quả
      if (success) {
        form.resetFields(); // chỉ reset nếu submit thành công
      }
    } catch (err) {
      console.error("Validation failed:", err);
    }
  };

  const isEdit = !!initialValues?.id;

  return (
    <Modal
      title={isEdit ? "Chỉnh sửa thông tin người dùng" : "Thêm người dùng mới"}
      open={open}
      onCancel={() => {
        form.resetFields();
        onCancel();
      }}
      onOk={handleOk}
      okText={isEdit ? "Cập nhật" : "Tạo"}
      cancelText="Hủy"
    >
      <Form form={form} layout="vertical">
        <Form.Item name="username" label="Username" rules={[{ required: true, message: "Vui lòng nhập username!" }]}>
          <Input />
        </Form.Item>

        <Form.Item name="first_name" label="First Name" rules={[{ required: true, message: "Vui lòng nhập tên!" }]}>
          <Input />
        </Form.Item>

        <Form.Item name="last_name" label="Last Name" rules={[{ required: true, message: "Vui lòng nhập họ!" }]}>
          <Input />
        </Form.Item>

        <Form.Item
          name="email"
          label="Email"
          rules={[
            {
              required: false,
              type: "email",
              message: "Vui lòng nhập email hợp lệ!",
            },
          ]}
        >
          <Input />
        </Form.Item>

        <Form.Item name="role_id" label="Vai trò" rules={[{ required: true, message: "Vui lòng chọn vai trò!" }]}>
          <Select
            placeholder="Chọn vai trò"
            options={roles.map((role) => ({
              value: role.id,
              label: role.name.charAt(0).toUpperCase() + role.name.slice(1),
            }))}
          />
        </Form.Item>
      </Form>
    </Modal>
  );
}
