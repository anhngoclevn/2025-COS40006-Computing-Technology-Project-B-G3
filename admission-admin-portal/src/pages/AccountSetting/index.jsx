import { useEffect, useState } from "react";
import { Typography, Avatar, Form, Input, Divider, Space, Card, Button, Row, Col, message } from "antd";
import { UserOutlined } from "@ant-design/icons";
import { useSelector, useDispatch } from "react-redux";
import { updateAccountInfo } from "./services";
import { updateUserInfo } from "../../store/slices/authSlice";

const { Title } = Typography;

export default function AccountInfo() {
  const [form] = Form.useForm();
  const dispatch = useDispatch();

  // Lấy user từ store
  const storeUser = useSelector((state) => state.auth.user);
  const [loading, setLoading] = useState(false);

  // Debug: log state user mỗi khi thay đổi
  useEffect(() => {
    if (storeUser) {
      form.setFieldsValue(storeUser);
    }
  }, [storeUser, form]);

  const handleUpdate = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      const { data } = await updateAccountInfo(values);

      if (data && data.user) {
        dispatch(updateUserInfo(data.user)); // chỉ dispatch phần user
        form.setFieldsValue(data.user); // cập nhật form
        message.success(data.message || "Cập nhật thông tin thành công!");
      }
    } catch (err) {
      console.error("Error updating account info:", err);
      message.error("Cập nhật thất bại!");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Title level={3}>Quản lý tài khoản</Title>
      <Divider />
      <div style={{ display: "flex", justifyContent: "center", marginTop: 60 }}>
        <Card
          style={{
            width: 600,
            padding: 32,
            marginBottom: 32,
            boxShadow: "0 2px 8px rgba(0, 0, 0, 0.1)",
            borderRadius: 12,
          }}
        >
          <Space direction="vertical" style={{ width: "100%" }} size="large" align="center">
            <Avatar size={80} icon={<UserOutlined />} />
            <Title level={4}>Thông tin người dùng</Title>
          </Space>

          <Form form={form} layout="vertical" style={{ marginTop: 32 }}>
            <Form.Item label="Username" name="username">
              <Input disabled />
            </Form.Item>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item label="First Name" name="first_name">
                  <Input />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item label="Last Name" name="last_name">
                  <Input />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item label="Email" name="email">
              <Input />
            </Form.Item>

            <Form.Item label="Role" name="role">
              <Input disabled />
            </Form.Item>

            <Form.Item style={{ textAlign: "right", marginTop: 24 }}>
              <Button type="primary" onClick={handleUpdate} loading={loading}>
                Cập nhật thông tin
              </Button>
            </Form.Item>
          </Form>
        </Card>
      </div>
    </>
  );
}
