import axios from "axios";
import {ElMessage} from "element-plus";

export const my_axios = axios.create({
    baseURL: "http://127.0.0.1:8000",
    timeout: 10000,
});


// 获取完整 url
export const get_full_url = (path: string) => my_axios.getUri({url: path})

// 后端错误信息显示
export const handleError = (error: any) => {
    let data = error.response?.data ?? JSON.parse(error.message)
    ElMessage.error(data?.detail ?? error.message)
}
