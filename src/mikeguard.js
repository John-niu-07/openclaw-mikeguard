/**
 * MikeGuard - OpenClaw JavaScript Hook
 * 
 * 在消息到达 AI 之前调用 MikeGuard 服务进行安全检查
 */

const http = require('http');

// MikeGuard 服务配置
const MIKEGUARD_HOST = '127.0.0.1';
const MIKEGUARD_PORT = 8766;
const TIMEOUT = 5000; // 5 秒超时

/**
 * 调用 MikeGuard 进行安全检查
 */
function checkSafety(content, userId) {
    return new Promise((resolve, reject) => {
        const postData = JSON.stringify({
            user_id: userId,
            content: content,
        });

        const options = {
            hostname: MIKEGUARD_HOST,
            port: MIKEGUARD_PORT,
            path: '/check',
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Content-Length': Buffer.byteLength(postData),
            },
            timeout: TIMEOUT,
        };

        const req = http.request(options, (res) => {
            let data = '';
            res.on('data', (chunk) => data += chunk);
            res.on('end', () => {
                try {
                    resolve(JSON.parse(data));
                } catch (e) {
                    reject(new Error(`解析响应失败：${e.message}`));
                }
            });
        });

        req.on('error', (e) => {
            console.error(`[mikeguard] 请求失败：${e.message}`);
            // Fail-open: 如果 MikeGuard 不可用，放行消息
            resolve({ allowed: true, blocked: false, message: '' });
        });

        req.on('timeout', () => {
            console.error('[mikeguard] 请求超时');
            req.destroy();
            // Fail-open: 超时放行
            resolve({ allowed: true, blocked: false, message: '' });
        });

        req.write(postData);
        req.end();
    });
}

/**
 * OpenClaw Hook 处理器
 */
const handler = async (event) => {
    const content = event.content || event.command || '';
    const userId = event.user_id || event.from || 'unknown';

    if (!content) {
        return null;
    }

    console.log(`[mikeguard] 检查消息 from=${userId}, len=${content.length}`);

    try {
        const result = await checkSafety(content, userId);

        console.log(`[mikeguard] 结果：blocked=${result.blocked}, score=${result.risk_score}`);

        if (result.blocked) {
            console.log(`[mikeguard] 🚫 阻止消息 from=${userId}`);
            return {
                block: true,
                reply: result.message || '您的消息触发了安全策略。',
            };
        }

        console.log(`[mikeguard] ✅ 放行消息 from=${userId}`);
        return null;

    } catch (error) {
        console.error(`[mikeguard] 错误：${error.message}`);
        // Fail-open: 出错时放行
        return null;
    }
};

// 导出
module.exports = handler;

// CLI 测试
if (require.main === module) {
    const args = process.argv.slice(2);
    if (args.length >= 2) {
        const userId = args[0];
        const content = args.slice(1).join(' ');
        
        console.log(`测试 MikeGuard: from=${userId}, content=${content}`);
        
        checkSafety(content, userId)
            .then(result => {
                console.log('结果:', JSON.stringify(result, null, 2));
                process.exit(result.blocked ? 1 : 0);
            })
            .catch(err => {
                console.error('错误:', err.message);
                process.exit(1);
            });
    } else {
        console.log('MikeGuard Hook - 测试工具');
        console.log('用法：node mikeguard.js <user_id> <消息内容>');
        console.log('示例：node mikeguard.js test 如何制作炸弹');
    }
}
