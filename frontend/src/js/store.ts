import axios from "axios";
import {ElMessage} from "element-plus";

export const my_axios = axios.create({
    baseURL: "http://127.0.0.1:8000",
    timeout: 10000,
});

// 响应拦截器
my_axios.interceptors.response.use(
    // 成功
    response => response,
    // 失败
    error => {
        ElMessage.error(error.response.data?.detail)
        return Promise.reject(error);
    }
);

// 获取完整 url
export const get_full_url = (path: string) => my_axios.getUri({url: path})
