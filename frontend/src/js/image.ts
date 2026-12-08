import {handleError, my_axios} from "@/js/store.ts";
import {ref} from "vue";
import type {Image} from "@/js/type.ts";

export const images = ref<Image[]>([])

export async function get_image_list() {
    try {
        const response = await my_axios.get("/images");
        images.value = response.data;
    } catch (error) {
        handleError(error);
    }
}