import { Form, Input, Button, Card, Typography, message } from "antd";
import { useDispatch } from "react-redux";
import { useNavigate } from "react-router-dom";
import { loginSuccess } from "../../store/slices/authSlice";
import { loginApi, fetchUserInfo } from "./services";

const { Title } = Typography;

export default function Login() {
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const onFinish = async (values) => {
    try {
      const response = await loginApi(values);
      const { access_token, refresh_token, must_change_password } = response.data;

      const userRes = await fetchUserInfo(access_token);
      const user = userRes.data;

      dispatch(
        loginSuccess({
          user,
          accessToken: access_token,
          refreshToken: refresh_token,
        })
      );

      message.success("Đăng nhập thành công");

      if (must_change_password) {
        navigate("/account/change-password");
      } else {
        navigate("/");
      }
    } catch (error) {
      console.error(error);
      message.error(error?.response?.data?.msg || "Đăng nhập thất bại");
    }
  };

  return (
    <Card style={{ width: 350 }}>
      <Title level={3} style={{ textAlign: "center" }}>
        Đăng nhập
      </Title>
      <Form layout="vertical" onFinish={onFinish}>
        <Form.Item label="Tên đăng nhập" name="username" rules={[{ required: true, message: "Vui lòng nhập tên đăng nhập!" }]}>
          <Input />
        </Form.Item>

        <Form.Item label="Mật khẩu" name="password" rules={[{ required: true, message: "Vui lòng nhập mật khẩu!" }]}>
          <Input.Password />
        </Form.Item>

        <Form.Item>
          <Button type="primary" htmlType="submit" block>
            Đăng nhập
          </Button>
        </Form.Item>
      </Form>
    </Card>
  );
}
