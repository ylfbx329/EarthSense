import {ref, shallowRef} from "vue";
import axios from "axios";
import {ElMessage} from "element-plus";
import type {Image} from "@/type.ts";

export const my_axios = axios.create({
    baseURL: "http://127.0.0.1:8000",
    timeout: 10000,
});

export const images = ref<Image[]>([])

export const map = shallowRef()

export const latitude = ref()
export const longitude = ref()
export const zoom = ref()

// 获取完整 url
export const get_full_url = (path: string) => my_axios.getUri({url: path})

// 后端错误信息显示
export const handleError = (error: any) => {
    let data = error.response?.data ?? JSON.parse(error.message)
    ElMessage.error(data?.detail ?? error.message)
}

