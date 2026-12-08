import {ref} from "vue";
import {handleError, my_axios} from "@/js/store.ts";
import type {Layer} from "@/js/type.ts";

export const default_setting: Layer = {
    id: "",
    image_id: "",
    config_hash: "",
    name: "",
    order: 0,
    visible: true,
    bands: [],
    stretch_type: 'optim_linear',
    stretch_range: 2,
    thumbnail_url: "",
}
export const layer_settings = ref<Layer>({...default_setting})
export const layers = ref<Layer[]>([])

export async function update_layer(setting: Layer) {
    try {
        const response = await my_axios.put(`/layers/${setting.id}`, setting)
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


