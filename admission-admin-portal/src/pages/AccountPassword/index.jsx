import { useState } from "react";
import { Typography, Form, Input, Button, Card, Divider, message, Space } from "antd";
import { changePassword } from "./services";

const { Title } = Typography;

export default function ChangePassword() {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleChangePassword = async () => {
    try {
      const values = await form.validateFields();
      const { currentPassword, newPassword, confirmPassword } = values;

      if (newPassword !== confirmPassword) {
        message.error("Mật khẩu mới và xác nhận không khớp.");
        return;
      }

      setLoading(true);

      await changePassword(currentPassword, newPassword, confirmPassword);

      message.success("Đổi mật khẩu thành công.");
      form.resetFields();
    } catch (error) {
      console.error(error);
      message.error(error?.response?.data?.message || "Đổi mật khẩu thất bại.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Title level={3}>Quản lý tài khoản</Title>
      <Divider />
      <div
        style={{
          display: "flex",
          justifyContent: "center",
          marginTop: 60,
        }}
      >
        <Card
          style={{
            width: 500,
            padding: 32,
            boxShadow: "0 2px 8px rgba(0, 0, 0, 0.1)",
            borderRadius: 12,
          }}
        >
          <Space
            direction="vertical"
            style={{ width: "100%" }}
            size="large"
            // align="center"
          >
            <Title level={4}>Đổi mật khẩu</Title>
            <Form form={form} layout="vertical" onFinish={handleChangePassword}>
              <Form.Item
                label="Mật khẩu hiện tại"
                name="currentPassword"
                rules={[
                  {
                    required: true,
                    message: "Vui lòng nhập mật khẩu hiện tại",
                  },
                ]}
              >
                <Input.Password />
              </Form.Item>

              <Form.Item label="Mật khẩu mới" name="newPassword" rules={[{ required: true, message: "Vui lòng nhập mật khẩu mới" }]}>
                <Input.Password />
              </Form.Item>

              <Form.Item label="Xác nhận mật khẩu mới" name="confirmPassword" rules={[{ required: true, message: "Vui lòng xác nhận mật khẩu mới" }]}>
                <Input.Password />
              </Form.Item>

              <Form.Item style={{ textAlign: "right" }}>
                <Button type="primary" htmlType="submit" loading={loading}>
                  Đổi mật khẩu
                </Button>
              </Form.Item>
            </Form>
          </Space>
        </Card>
      </div>
    </>
  );
}
