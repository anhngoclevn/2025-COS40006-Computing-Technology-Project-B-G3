import { Spin } from 'antd';

export default function Loading({ loading = false, tip = 'Loading...', children }) {
    return (
        <Spin spinning={loading} tip={tip} size="large" style={{ width: '100%' }}>
            <div style={{ minHeight: 200 }}>{children}</div>
        </Spin>
    );
}
