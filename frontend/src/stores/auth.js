import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import {toast} from 'vue3-toastify'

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
  const apps = ref([]);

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
        console.log('Company details set')
      }
    } catch (error) {
      console.error('Error fetching company details:', error)
    }
  }
  function clearCompanyDetails(){
    companyDetails.value = null; 
  }
   async function loadApplicationsOfDrive(drive_id){
    const authStore = useAuthStore();
    try{
      const response = await fetch(`http://127.0.0.1:5000/applications/drive/${drive_id}`, {
        headers: {
          'Authorization': `Bearer${authStore.auth_token}`
        }
      });
      if (response.ok) {
    const data = await response.json();
    apps.value = data?.apps || []; 
    return apps.value; 
} else {
        apps.value = [];
      }
    } catch (error) {
      console.error("Error fetching applications:", error);
      apps.value = [];
    }
  }
  return { companyDetails, setCompanyDetails,clearCompanyDetails ,loadApplicationsOfDrive }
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

export const useStudentStore = defineStore('student', () => {
  const applications = ref([]);
  const studentDetails = ref(null)
  const studentRemindersList = ref([]);
  async function setStudentDetails(auth_token) {
    studentDetails.value = null
    
    try {
      const response = await fetch('http://127.0.0.1:5000/student/details', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${auth_token}`
        }
      })
      if (response.ok) {
        const data = await response.json()
        studentDetails.value = data.student
      }
    } catch (error) {
      console.error('Error fetching student details:', error)
    }
  }
  function clearStudentDetails(){
    studentDetails.value = null; 
  }

async function studentsApplications(targetStudentId = null) {
  const student_id = targetStudentId || studentDetails.value?.id;

  if (!student_id) return; 
  const authStore = useAuthStore();;
    try {
      const response = await fetch(`http://127.0.0.1:5000/applications/student/${student_id}`, {
        headers: {
          'Authorization': `Bearer ${authStore.auth_token}`
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        applications.value = data.apps;
      }
    } catch (error) {
      console.error("Error fetching applications:", error);
    }
  }
  const hasAppliedToDrive = (driveId) => {
    return applications?.value.some(app => app.drive_id === Number(driveId));
}

async function reminders(){
  const studentId = studentDetails.value?.id;
  if (!studentId) {
    toast.error("Student details not found. Please log in again.");
    return { success: false };
  }
  const authStore=useAuthStore();
  try {
    const response = await fetch(`http://127.0.0.1:5000/reminders/${studentId}`, {
      method: "GET",
      headers: {
        "Authorization": `Bearer ${authStore.auth_token}`
      }
      })
    if (response.ok) {
  const data = await response.json();
  studentRemindersList.value = data.reminders || data; 
  return { success: true };
}else {
      const errorData = await response.json();
      toast.error(`Failed to fetch reminders: ${errorData.message}`);
    }
  } catch (error) {
    toast.error("A network or server error occurred.")
}}

const reminderActive = (driveId) => {
    return studentRemindersList.value?.some(reminder => reminder.drive_id === Number(driveId)) || false;
};

async function setReminder(driveId) {
  const studentId = studentDetails.value?.id;
  if (!studentId) {
    toast.error("Student details not found. Please log in again.");
    return { success: false };
  }
  const authStore = useAuthStore();
  authStore.startLoading();
  const studentStore=useStudentStore();
  try {
    const response = await fetch("http://127.0.0.1:5000/reminders/set", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify({
        student_id: studentId,
        drive_id: driveId
      })
    });
    if (response.ok) {
      toast.success("Reminder set successfully!");
      studentStore.reminders(studentId)
      return { success: true };
    } else {
      const errorData = await response.json();
      toast.error(`Failed to set reminder: ${errorData.message}`);
      return { success: false };
    }
  } catch (error) {
    console.error("Error setting reminder:", error);
    toast.error("A network or server error occurred.");
    return { success: false };
  } finally {
    authStore.stopLoading();
  }
}

  async function applyForDrive(driveId) {
  const studentId = studentDetails.value?.id;

  if (!studentId) {
    toast.error("Student details not found. Please log in again.");
    return;
  }

  const authStore = useAuthStore();
  authStore.startLoading();

  try {
    const response = await fetch("http://127.0.0.1:5000/applications/apply", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${authStore.auth_token}`
      },
      body: JSON.stringify({
        student_id: studentId,
        drive_id: driveId
      })
    });

    if (response.ok) {
      await studentsApplications();
      toast.success("Successfully applied to the drive!");
    } else {
      const errorData = await response.json();
      toast.error(`Application failed: ${errorData.message}`);
    }
  } catch (error) {
    console.error("Error applying for drive:", error);
    toast.error("A network or server error occurred.");
  }
  authStore.stopLoading();
}
  return {setStudentDetails,clearStudentDetails,studentDetails,studentsApplications,applications,hasAppliedToDrive,applyForDrive ,setReminder,studentRemindersList,reminders,reminderActive};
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
        driveCount.value = data.drives || 0;
        companyCount.value = data.companies || 0;
        studentCount.value = data.students || 0;
        applicationsCount.value = data.applications || 0;
      }
    } catch (error) {
      console.error("Error fetching counts:", error);
    }
  };

 

 return { driveCount, companyCount, studentCount, applicationsCount, loadCounts};
});

export const useApplicatonStore= defineStore('applications', () => {
  const scheduledInterviews=ref([]);
  const authStore = useAuthStore();
  async function loadscheduledInterviews(){
    try {
      const response = await fetch('http://127.0.0.1:5000/interview/scheduled', {
        headers: {
          'Authorization': `Bearer ${authStore.auth_token}`
        }
      });
      if(response.ok){
        const data= await response.json()
        scheduledInterviews.value=data.interviews
      }else{
        console.log("error fetching")
      }}
      catch (error) {
      console.error("Error fetching counts:", error);
    }
  }
 return{loadscheduledInterviews,scheduledInterviews}
}
)