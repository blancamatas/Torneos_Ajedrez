import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomePagePlayerView.vue'
import FaqView from '@/views/FaqView.vue'
import LoginView from '@/views/LoginView.vue'
import LogoutView from '@/views/LogoutView.vue'
import TournamentDetail from '../views/TournamentDetail.vue'
import CreateTournament from '../views/CreateTournament.vue'
import { useAuthStore } from '@/stores/auth.store';

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView
  },
  {
    path: '/faq',
    name: 'faq',
    component: FaqView
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView
  },
  {
    path: '/logout',
    name: 'logout',
    component: LogoutView
  },
  {
    path: '/tournamentdetail/:id',
    name: 'tournamentdetail',
    component: TournamentDetail
  },
  {
    path: '/creategame',
    name: 'Creategame',
    component: CreateTournament,
    meta: { requiresAuth: true },
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login'); 
  } else {
    next(); 
  }
});

export default router