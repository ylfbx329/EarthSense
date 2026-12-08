export interface Image {
    id: string;
    filename: string;
    size: number;
    width: number;
    height: number;
    band_count: number;
    band_names: string[];
    bounds: number[];
    thumbnail_url: string;
    create_time: Date;
}

export interface Layer {
    id: string;
    image_id: string;
    config_hash: string;
    name: string;
    order: Number;
    visible: boolean;
    bands: number[]
    stretch_type: string;
    stretch_range: number;
    thumbnail_url: string;
}