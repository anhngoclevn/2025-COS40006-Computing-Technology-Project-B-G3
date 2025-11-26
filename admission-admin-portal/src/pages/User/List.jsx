import { useState } from "react";
import { Table, Button, Popconfirm, Tag, Space, Input, Row, Col } from "antd";

export default function UserList({ data, total, page, pageSize, onPageChange, onPageSizeChange, onLock, onUnlock, onResetPassword, onDelete, onBulkDelete, onBulkReset, onBulkLock, onBulkUnlock, onCreate, onSearch, onEdit }) {
  const [selectedUsers, setSelectedUsers] = useState([]);
  const [searchValue, setSearchValue] = useState("");

  const columns = [
    {
      title: "Username",
      dataIndex: "username",
      key: "username",
    },
    {
      title: "First Name",
      dataIndex: "first_name",
      key: "first_name",
    },
    {
      title: "Last Name",
      dataIndex: "last_name",
      key: "last_name",
    },
    {
      title: "Role",
      dataIndex: "role",
      key: "role",
      render: (role) => {
        let color = role === "admin" ? "geekblue" : "gold";
        const label = role === "admin" ? "Admin" : "Supporter";
        return <Tag color={color}>{label}</Tag>;
      },
    },
    {
      title: "Created At",
      dataIndex: "created_at",
      key: "created_at",
      render: (value) => new Date(value).toLocaleString(),
    },
    {
      title: "Created By",
      dataIndex: "creator",
      key: "created_by",
    },
    {
      title: "Is Active",
      dataIndex: "is_active",
      key: "is_active",
      render: (value) => <Tag color={value ? "green" : "red"}>{value ? "Active" : "Locked"}</Tag>,
    },
    {
      title: "Action",
      key: "action",
      render: (_, user) => (
        <Space size="small">
          <Button type="default" size="small" onClick={() => onEdit(user)}>
            Chỉnh sửa
          </Button>

          <Popconfirm title={user.is_active ? "Khóa người dùng?" : "Mở khóa người dùng?"} onConfirm={() => (user.is_active ? onLock(user) : onUnlock(user))} okText="Xác nhận" cancelText="Hủy">
            <Button type="default" size="small" danger={user.is_active}>
              {user.is_active ? "Lock User" : "Unlock"}
            </Button>
          </Popconfirm>

          <Popconfirm title={`Reset mật khẩu cho ${user.username}?`} onConfirm={() => onResetPassword(user)} okText="Đồng ý" cancelText="Hủy">
            <Button type="default" size="small">
              Reset Password
            </Button>
          </Popconfirm>

          <Popconfirm title={`Xóa người dùng ${user.username}?`} onConfirm={() => onDelete(user)} okText="Xóa" cancelText="Hủy">
            <Button type="default" size="small" danger>
              Xoá
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <>
      <Row justify="space-between" align="middle" style={{ marginBottom: 24 }}>
        <Col>
          <Input.Search placeholder="Tìm theo tên người dùng..." allowClear enterButton="Tìm" value={searchValue} onChange={(e) => setSearchValue(e.target.value)} onSearch={(value) => onSearch(value)} style={{ width: 300 }} />
        </Col>
        <Col>
          <Space>
            <Popconfirm
              title="Xác nhận xóa các người dùng đã chọn?"
              onConfirm={() => {
                onBulkDelete(selectedUsers);
                setSelectedUsers([]);
              }}
              okText="Xóa"
              cancelText="Hủy"
              disabled={selectedUsers.length === 0}
            >
              <Button danger disabled={selectedUsers.length === 0}>
                Xoá nhiều
              </Button>
            </Popconfirm>

            <Popconfirm title="Xác nhận reset mật khẩu cho các người dùng đã chọn?" onConfirm={() => onBulkReset(selectedUsers)} okText="Đồng ý" cancelText="Hủy" disabled={selectedUsers.length === 0}>
              <Button disabled={selectedUsers.length === 0}>Reset mật khẩu</Button>
            </Popconfirm>

            <Popconfirm title={"Khóa các người dùng đã chọn?"} onConfirm={() => onBulkLock(selectedUsers)} okText="Xác nhận" cancelText="Hủy" disabled={selectedUsers.length === 0}>
              <Button disabled={selectedUsers.length === 0}>{"Khoá nhiều"}</Button>
            </Popconfirm>

            <Popconfirm title={"Mở khóa các người dùng đã chọn?"} onConfirm={() => onBulkUnlock(selectedUsers)} okText="Xác nhận" cancelText="Hủy" disabled={selectedUsers.length === 0}>
              <Button disabled={selectedUsers.length === 0}>{"Mở khóa nhiều"}</Button>
            </Popconfirm>

            <Button type="primary" onClick={onCreate}>
              Tạo người dùng
            </Button>
          </Space>
        </Col>
      </Row>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={data}
        pagination={{ pageSize: pageSize, total: total, current: page, onChange: onPageChange, showSizeChanger: true, onShowSizeChange: onPageSizeChange }}
        scroll={{ x: true }}
        rowSelection={{
          selectedRowKeys: selectedUsers.map((u) => u.id),
          onChange: (_, selectedRows) => setSelectedUsers(selectedRows),
        }}
      />
    </>
  );
}
