import {ref} from "vue";
import {handleError, my_axios} from "@/js/store.ts";
import type {Layer} from "@/type.ts";

export const default_setting: Layer = {
    id: "",
    image_id: "",
    name: "",
    order: 0,
    visible: true,
    bands: [],
    stretch_type: 'optim_linear',
    stretch_range: 2,

    band_count: 0,
    thumbnail_url: "",
}
export const layer_settings = ref<Layer>({...default_setting})
export const layers = ref<Layer[]>([])

export async function update_setting(setting: Layer) {
    try {
        const response = await my_axios.put("/layer/setting", setting)
        // console.log(layer_data)
    } catch (error) {
        handleError(error)
    }
    await get_layers();
}

export async function get_layers() {
    try {
        const response = await my_axios.get("/layers");
        layers.value = response.data;
    } catch (error) {
        handleError(error);
    }
}


