import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import { useAuthStore } from '@/stores/auth';



const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
      meta: { isPublic: true }
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { isPublic: true }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterView.vue'),
      meta: { isPublic: true }
    },
    
    {
      path: '/admin-dashboard',
      name: 'admin-dashboard',
      component: () => import('../views/AdminDashboard.vue')
    },
    {
      path: '/company-dashboard',
      name: 'company-dashboard',
      component: () => import('../views/CompanyDashboard.vue'),
      redirect:'/company-dashboard/active',
      children :[
      { path: '',
      component:() => import('../views/CompanyHome.vue'),
      children: [
         {
      path: 'upcoming',
      component: () => import('../components/CompanyUpcomingDrives.vue')
    },{
      path: 'active',
      component: () => import('../components/CompanyActiveDrives.vue')
    },
  {
      path: 'create-drive',
      component: () => import('../components/CompanyCreateDrive.vue')
    }]},
   {
      path: 'profile',
      name: 'company-profile',
      component: () => import('../views/CompanyProfile.vue')
    },]
    },
    {
      path: '/company-pending',
      name: 'company-pending',
      component: () => import('../views/CompanyPendingView.vue')
    },
    {
      path: '/company-rejected',
      name: 'company-rejected',
      component: () => import('../views/CompanyRejectedView.vue')
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('../views/StudentDashboard.vue')
    }
  ]
  })

router.beforeEach((to, from) => {
  const authStore = useAuthStore();
  console.log("GUARD CHECK - Role:", authStore.userRole, "Status:", authStore.approval_status);

  if (!to.meta.isPublic && !authStore.isAuthenticated) {
    alert('Please login to access this page');
    return '/login';
  }
  if (to.meta.isPublic && authStore.isAuthenticated && (to.path === '/login' || to.path === '/register')) {
    if (authStore.userRole === 'admin') return '/admin-dashboard';
    if (authStore.userRole === 'company') return '/company-dashboard';
    return '/dashboard'; 
  }

  if (to.path === '/admin-dashboard' && authStore.userRole !== 'admin') {
    alert('You are not authorized to access this page');
    return '/login';
  }
 // 💡 FIX: Nest the status checks INSIDE the company-dashboard path check
  if (to.path === '/company-dashboard') {
    if (authStore.userRole !== 'company') {
      alert('You are not authorized to access this page');
      return '/login';
    }
    
    // Move the checks inside here so they only run for this path!
    if (authStore.approval_status === 'pending') {
      alert('Your company account is still pending approval. Please wait for admin approval.');
      return '/company-pending';
    }
    
    if (authStore.approval_status === 'rejected') {
      alert('Your company account has been rejected. Please contact support for more information.');
      return '/company-rejected';
    }
  } // <-- This curly brace now safely closes everything for /company-dashboard

  // Now, lock down the landing pages so people can't view them unless they belong there
  if (to.path === '/company-pending' && (authStore.userRole !== 'company' || authStore.approval_status !== 'pending')) {
    alert('You are not authorized to access this page');
    return '/login';
  }

  if (to.path === '/company-rejected' && (authStore.userRole !== 'company' || authStore.approval_status !== 'rejected')) {
    alert('You are not authorized to access this page');
    return '/login';
  }
  if (to.path === '/dashboard' && authStore.userRole !== 'student') {
    alert('You are not authorized to access this page');
    return '/login';
  }

});

export default router;
