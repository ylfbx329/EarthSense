import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import ImageView from '../views/ImageView.vue'
import TmpView from '@/views/TmpView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/images',
      name: 'images',
      component: ImageView,
    },
    {
      path: '/c_task/classify',
      name: 'classify',
      component: HomeView,
    },
    {
      path: '/c_task/segment',
      name: 'segment',
      component: HomeView,
    },
    {
      path: '/c_task/tgt_detect',
      name: 'tgt_detect',
      component: HomeView,
    },
    {
      path: '/c_task/chg_detect',
      name: 'chg_detect',
      component: HomeView,
    },
    {
      path: '/s_task/invert',
      name: 'invert',
      component: HomeView,
    },
    {
      path: '/s_task/map',
      name: 'map',
      component: TmpView,
    },
  ],
})

export default router
