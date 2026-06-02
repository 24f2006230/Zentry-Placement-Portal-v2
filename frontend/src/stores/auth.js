import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', () => {
  const auth_token = ref(localStorage.getItem('token') || null)
  const userRole = ref(localStorage.getItem('user_role') || null)
  const approval_status = ref(localStorage.getItem('approval_status') || null)
  const isAuthenticated = computed(() => auth_token.value!=null)

  const loading = ref(false)

  function startLoading() {
    loading.value = true
  }

  function stopLoading() {
    loading.value = false
  }

  function setUser(token ,role, status) {
    auth_token.value = token
    userRole.value = role
    approval_status.value = status || null
    localStorage.setItem('token', auth_token.value)
    localStorage.setItem('user_role', userRole.value)
    if (userRole.value === 'company') {
      localStorage.setItem('approval_status', approval_status.value)
    }else {
    localStorage.removeItem('approval_status'); 
  }
  }
  
  function clearUser() {
    auth_token.value = null
    userRole.value = null
    approval_status.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user_role')
    localStorage.removeItem('approval_status')
  }


  return { auth_token, userRole, isAuthenticated, setUser, clearUser , approval_status ,startLoading,stopLoading ,loading}
})

export const useCompanyStore = defineStore('company', () => {
  const companyDetails = ref(null)
  async function setCompanyDetails(auth_token , username) {
    companyDetails.value = null
    try {
      const response = await fetch('http://127.0.0.1:5000/company/details', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${auth_token}`
        }
      })
      if (response.ok) {
        const data = await response.json()
        companyDetails.value = data
      }
    } catch (error) {
      console.error('Error fetching company details:', error)
    }
  }
  function clearCompanyDetails(){
    companyDetails.value = null; 
  }
  return { companyDetails, setCompanyDetails,clearCompanyDetails }
})

export const useDriveStore = defineStore('drive', () => {
  const drives = ref([]);
  const authStore = useAuthStore();

  async function loadDrivesByStatus(status,company_id) {
    try {
      const response = await fetch(`http://127.0.0.1:5000/drives/${status}/${company_id}`, {
        headers: {
          'Authorization': `Bearer ${authStore.auth_token}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        drives.value = data.drives;
      } else {
        drives.value = [];
      }
    } catch (error) {
      console.error("Error fetching drives:", error);
      drives.value = [];
    }
  }

  return { drives, loadDrivesByStatus };
});

export const useCountStore = defineStore('count', () => {
  const driveCount = ref('');
  const companyCount = ref('');
  const studentCount = ref('');
  const applicationsCount = ref('');
  const authStore = useAuthStore();
  
  async function loadCounts() {
    try {
      const response = await fetch('http://127.0.0.1:5000/counts', {
        headers: {
          'Authorization': `Bearer ${authStore.auth_token}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        driveCount.value = data.drives;
        companyCount.value = data.companies;
        studentCount.value = data.students;
        applicationsCount.value = data.applications;
      }
    } catch (error) {
      console.error("Error fetching counts:", error);
    }
  }

  return { driveCount, companyCount, studentCount, applicationsCount, loadCounts };
});
