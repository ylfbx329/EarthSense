import {computed} from "vue";
import type {Image} from "@/js/type.ts";
import {images} from "@/js/image.ts";

export const ndvi_data = computed(() => {
    return images.value.map((image: Image) => ({
        name: image.filename,
        value: image.id,
        band_name: image.band_names.map((name, index) => ({
            name: name,
            value: index
        }))
    }))
})