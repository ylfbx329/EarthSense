import myAxios from '@/request.ts'

export interface ImageReq {
  query: {
    product_id: string
    satellite_type: string[]
  }
  page: number
  size: number
}

export interface SatelliteTypeResp {
  id: number
  name: string
}

export interface Image {
  id: number
  product_id: string
  satellite_type_name: string
  quicklook_url: string
}

export interface ImageResp {
  items: Image[]
  page: number
  pages: number
  size: number
  total: number
}

export const get_satellite_types = async () => {
  return await myAxios.request({
    url: '/api/images/types',
    method: 'GET',
  })
}

export const get_images = async (param: ImageReq) => {
  return await myAxios.request({
    url: '/api/images',
    method: 'POST',
    params: {
      page: param.page,
      size: param.size,
    },
    data: param.query,
  })
}
