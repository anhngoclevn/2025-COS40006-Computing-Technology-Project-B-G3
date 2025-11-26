import { useState } from "react";
import { Table, Button, Space, Popconfirm, Row, Col, Input, Tag } from "antd";

export default function AdmissionDataList({
  data,
  total,
  page,
  pageSize,
  onPageChange,
  onPageSizeChange,
  onDelete,
  onBulkDelete,
  onCreate,
  onSearch,
  onEdit,
  onToggleActive,
}) {
  const [selectedAdmissionDatas, setSelectedAdmissionDatas] = useState([]);
  const [searchValue, setSearchValue] = useState("");

  const columns = [
    {
      title: "Category",
      dataIndex: "category",
      key: "category",
    },
    {
      title: "Details",
      dataIndex: "details",
      key: "details",
      render: (text) =>
        text?.split("\n").map((line, index) => <div key={index}>{line}</div>),
    },
    {
      title: "Is Active",
      dataIndex: "is_active",
      key: "is_active",
      render: (value) => (
        <Tag color={value ? "green" : "red"} style={{ fontWeight: 600 }}>
          {value ? "Active" : "Inactive"}
        </Tag>
      ),
    },
    {
      title: "Created by",
      dataIndex: "created_by",
      key: "created_by",
    },
    {
      title: "Created at",
      dataIndex: "created_at",
      key: "created_at",
      render: (value) =>
        value
          ? new Date(value).toLocaleString("vi-VN", {
              timeZone: "Asia/Ho_Chi_Minh",
            })
          : "—",
    },
    {
      title: "Last modified by",
      dataIndex: "last_modified_by",
      key: "last_modified_by",
    },
    {
      title: "Last modified at",
      dataIndex: "last_modified_at",
      key: "last_modified_at",
       render: (value) =>
        value
          ? new Date(value).toLocaleString("vi-VN", {
              timeZone: "Asia/Ho_Chi_Minh",
            })
          : "—",
    },
    {
      title: "Action",
      key: "action",
      render: (_, admissionData) => (
        <Space size="small">
          {/* Chỉnh sửa */}
          <Button type="default" size="small" onClick={() => onEdit(admissionData)}>
            Chỉnh sửa
          </Button>

          
          <Popconfirm
            title={
              admissionData.is_active
                ? "Khóa dữ liệu tuyển sinh này?"
                : "Mở khóa dữ liệu tuyển sinh này?"
            }
            onConfirm={() => onToggleActive(admissionData)}
            okText="Xác nhận"
            cancelText="Hủy"
          >
            <Button
              size="small"
              danger={admissionData.is_active}
              type={admissionData.is_active ? "default" : "primary"}
            >
              {admissionData.is_active ? "Lock Data" : "Unlock Data"}
            </Button>
          </Popconfirm>

          {/* Xóa */}
          <Popconfirm
            title={`Xóa thông tin ${admissionData.category}?`}
            onConfirm={() => onDelete(admissionData)}
            okText="Xóa"
            cancelText="Hủy"
          >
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
          <Input.Search
            placeholder="Tìm theo tên chủ đề..."
            allowClear
            enterButton="Tìm"
            value={searchValue}
            onChange={(e) => setSearchValue(e.target.value)}
            onSearch={(value) => onSearch(value)}
            style={{ width: 300 }}
          />
        </Col>

        <Col>
          <Space>
            <Popconfirm
              title="Xác nhận xóa các thông tin đã chọn?"
              onConfirm={() => {
                onBulkDelete(selectedAdmissionDatas);
                setSelectedAdmissionDatas([]);
              }}
              okText="Xóa"
              cancelText="Hủy"
              disabled={selectedAdmissionDatas.length === 0}
            >
              <Button danger disabled={selectedAdmissionDatas.length === 0}>
                Xoá nhiều
              </Button>
            </Popconfirm>

            <Button type="primary" onClick={onCreate}>
              Thêm thông tin mới
            </Button>
          </Space>
        </Col>
      </Row>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={data}
        pagination={{
          pageSize: pageSize,
          total: total,
          current: page,
          onChange: onPageChange,
          showSizeChanger: true,
          onShowSizeChange: onPageSizeChange,
        }}
        scroll={{ x: true }}
        rowSelection={{
          selectedRowKeys: selectedAdmissionDatas.map((u) => u.id),
          onChange: (_, selectedRows) => setSelectedAdmissionDatas(selectedRows),
        }}
      />
    </>
  );
}
