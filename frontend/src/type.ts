export interface Image {
    id: string;
    filename: string;
    size: number;
    width: number;
    height: number;
    band_count: number;
    thumbnail_url: string;
}

export interface Layer {
    id: string;
    image_id: string;
    name: string;
    order: Number;
    visible: boolean;
    bands: number[]
    stretch_type: string;
    stretch_range: number;

    band_count: number;
    thumbnail_url: string;
}