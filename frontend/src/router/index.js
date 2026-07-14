import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import { useAuthStore } from '@/stores/store.js';
import {toast} from 'vue3-toastify';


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
      component: () => import('../views/AdminDashboard.vue'),
      children:[
         {
          path: 'company/:id',
          name: 'admin-company-profile',
          component: () => import('../views/CompanyProfile.vue')
        },
        {
          path: 'student/:id',
          name: 'admin-student-profile',
          component: () => import('../views/StudentProfile.vue')
        },
        {
          path: 'search',
          name: 'admin-search',
          component: () => import('../components/AdminSearch.vue')
        },
        {
          path: 'drive/:id',
          name: 'admin-drive-info',
          component: () => import('../views/DriveInfo.vue')
        },
        {
          path: 'view/students',
          component: () => import('../views/StudentList.vue')
        },
        {
          path: 'view/companies',
          component: () => import('../views/CompaniesList.vue')
        },
        {
          path: 'view/applications',
          component: () => import('../views/ApplicationsList.vue')
        },
        {
          path: 'view/drives',
          component: () => import('../views/DrivesList.vue'),
          children:[
            {
              path: ':id',
              component: () => import('../views/DriveInfo.vue')
            }
          ]
        }
      ]
    },
    {
      path: '/company-dashboard',
      name: 'company-dashboard',
      component: () => import('../views/CompanyDashboard.vue'),
      redirect:'/company-dashboard/',
      children :[
      { path: '',
      component:() => import('../views/CompanyHome.vue'),
      redirect:'/company-dashboard/active',
      children: [
      {
      path: 'upcoming',
      component: () => import('../components/CompanyUpcomingDrives.vue')
      },
      {
      path: 'active',
      component: () => import('../components/CompanyActiveDrives.vue'),
      },
      {
          path: 'drive/:id',
          name: 'drive-info',
          props: true,
          component: () => import('../views/DriveInfo.vue')
      },
      {
          path: 'drive/:id/edit',
          name: 'drive-edit',
          props: true,
          component: () => import('../views/EditDrive.vue')
      },
      {
          path: 'drive/:drive_id/applications',
          name: 'drive-applications',
          props: true,
          component: () => import('../views/CompanyApplications.vue')
      },
      {
      path: 'create-drive',
      component: () => import('../views/CreateDrive.vue')
      },
      {
      path: 'closed',
      name:'drives-closed',
      component: () => import('../components/CompanyClosedDrives.vue'),
      }
    ]
  },
   {
      path: 'profile/:id',
      name: 'company-profile',
      component: () => import('../views/CompanyProfile.vue')
    }]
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
      path: '/company-blacklisted',
      name: 'company-blacklisted',
      component: () => import('../views/UserBlacklisted.vue')
    },
    {
      path: '/student-dashboard',
      name: 'dashboard',
      redirect:'/student-dashboard/home',
      component: () => import('../views/StudentDashboard.vue'),
      children:[
         {
          path: 'profile/:id',
          name: 'student-profile',
          component: () => import('../views/StudentProfile.vue')
        },
        {
          path: 'search',
          name: 'student-search',
          component: () => import('../components/StudentSearch.vue')
        
        },
        {
          path: 'applications',
          name: 'student-applications',
          component: () => import('../views/StudentApplications.vue')
        },
        {
          path: 'home',
          name: 'student-home',
          component: () => import('../views/StudentHome.vue'),
          children:[
          {
          path: 'drive/:id',
          name: 'driveinfo',
          props: true,
          component: () => import('../views/DriveInfo.vue')
          },
          {
          path: '/company-profile/:id',
          name: 'company-profile-student',
          component: () => import('../views/CompanyProfile.vue')
          }
          ]
        }]

    },
    {
          path: '/student-blacklisted',
          name: 'student-blacklisted',
          component: () => import('../views/UserBlacklisted.vue')
    },
    {
    path: '/:pathMatch(.*)*', 
    name: 'NotFound',
    component: () => import('../components/NotFound.vue')
  }
  ]
  })

router.beforeEach((to, from) => {
  const authStore = useAuthStore();

  if (!to.meta.isPublic && !authStore.isAuthenticated) {
    alert('Please login to access this page');
    return '/login';
  }
  if (to.meta.isPublic && authStore.isAuthenticated && (to.path === '/login' || to.path === '/register')) {
    if (authStore.userRole === 'admin') return '/admin-dashboard';
    if (authStore.userRole === 'company') return '/company-dashboard';
    if (authStore.userRole === 'student') return '/student-dashboard';
    return '/login';
}

  if (to.path === '/admin-dashboard' && authStore.userRole !== 'admin') {
    toast.error('You are not authorized to access this page');
    return '/login';
  }
  if (to.path.startsWith('/company-dashboard')) {
    if (authStore.userRole !== 'company') {
      toast.error('You are not authorized to access this page');
      return '/login';
    }
    else if (authStore.approval_status === 'pending') {
      toast.error('Please wait for admin approval.');
      return '/company-pending';
    }
    else if (authStore.approval_status === 'rejected') {
      toast.error('Your company account has been rejected.');
      return '/company-rejected';
    }
    else if (authStore.blacklisted === 'yes') {
      toast.error('You are blacklisted');
      return '/company-blacklisted';
    }
  }
  if (to.path === '/company-pending' && (authStore.userRole !== 'company' || authStore.approval_status !== 'pending')) {
    toast.error('You are not authorized to access this page');
    return '/login';
  }
  if (to.path === '/company-blacklisted' && (authStore.userRole !== 'company' || authStore.blacklisted !== 'yes')) {
    toast.error('You are not authorized to access this page');
    return '/login';
  }

  if (to.path === '/company-rejected' && (authStore.userRole !== 'company' || authStore.approval_status !== 'rejected')) {
    toast.error('You are not authorized to access this page');
    return '/login';
  }
   if (to.path.startsWith('/student-dashboard')) {
    if (authStore.userRole !== 'student') {
      toast.error('You are not authorized to access this page');
      return '/login';
    }
    else if (authStore.blacklisted === 'yes') {
      toast.error('You are blacklisted');
      return '/student-blacklisted';
    }
  }
});
export default router;
