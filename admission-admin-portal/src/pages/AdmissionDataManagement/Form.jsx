import { Form, Input, Modal } from "antd";
import { useEffect } from "react";

const { TextArea } = Input;

function AdmissionDataForm({ open, onCancel, onSubmit, initialValues }) {
  const [form] = Form.useForm();

  useEffect(() => {
      if (open && initialValues) {
        form.setFieldsValue(initialValues);
      }
    }, [initialValues, open, form]);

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
      title={isEdit ? "Chỉnh sửa thông tin tuyển sinh" : "Thêm thông tin tuyển sinh mới"}
      open={open}
      onCancel={() => {
        form.resetFields();
        onCancel();
      }}
      onOk={handleOk}
      okText={isEdit ? "Cập nhật" : "Thêm mới"}
      cancelText="Hủy"
    >
      <Form form={form} layout="vertical">
        <Form.Item name="category" label="Tiêu đề" rules={[{ required: true, message: "Vui lòng nhập tiêu đề!" }]}>
          <Input />
        </Form.Item>
        <Form.Item name="details" label="Nội dung" rules={[{ required: true, message: "Vui lòng nhập nội dung!" }]}>
          <TextArea rows={4} />
        </Form.Item>
      </Form>
    </Modal>
  );
}

export default AdmissionDataForm;
