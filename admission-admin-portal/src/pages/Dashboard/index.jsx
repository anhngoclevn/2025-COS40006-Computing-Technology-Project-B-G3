import { useEffect, useState } from "react";
import { Row, Col, Card, Typography, Statistic, Divider } from "antd";
import { getDashboardInfo } from "./services";
import { Pie } from "@ant-design/charts";
import Loading from "../../components/Loading";

const { Title } = Typography;

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const response = await getDashboardInfo();
        setData(response.data);
      } catch (error) {
        console.error("Failed to fetch dashboard data", error);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  if (loading || !data) {
    return <Loading loading />;
  }

  const answerRate = data.answer_rate || {};
  const answerRateData = [
    { type: "Trả lời thành công", value: answerRate.answered || 0 },
    { type: "Không trả lời được", value: answerRate.failed || 0 },
  ];

  return (
    <>
      <Title level={3}>Dashboard</Title>
      <Divider />

      <Row gutter={[16, 16]}>
        <Col xs={24} md={8}>
          <Card>
            <Statistic title="Tổng số cuộc hội thoại" value={data.total_conversations || 0} />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card>
            <Statistic title="Tổng số câu hỏi" value={data.total_questions || 0} />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card>
            <Statistic
              title="Tỉ lệ trả lời"
              value={answerRate.answered_percent || 0}
              suffix="%"
              precision={2}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }} align="stretch">
        <Col xs={24} md={12}>
          <Card title="Tỉ lệ trả lời câu hỏi" style={{ height: "100%" }}>
            <Pie
              data={answerRateData}
              angleField="value"
              colorField="type"
              radius={1}
              innerRadius={0.55}
              label={{
                type: "spider",
                content: "{name} ({percentage})",
              }}
              interactions={[{ type: "element-active" }]}
            />
          </Card>
        </Col>
        <Col xs={24} md={12}>
          <Card title="Chi tiết trả lời" style={{ height: "100%" }}>
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
              <Statistic
                title="Tổng số câu trả lời của bot"
                value={data.bot_answers || 0}
                valueStyle={{ color: "#0958d9" }}
              />
              <Statistic
                title="Trả lời thành công"
                value={answerRate.answered || 0}
                valueStyle={{ color: "#389e0d" }}
              />
              <Statistic
                title="Không trả lời được"
                value={answerRate.failed || 0}
                valueStyle={{ color: "#cf1322" }}
              />
              <Statistic
                title="Tỉ lệ không trả lời được"
                value={answerRate.failed_percent || 0}
                suffix="%"
                precision={2}
              />
            </div>
          </Card>
        </Col>
      </Row>
    </>
  );
}
