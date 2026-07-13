<script setup>
import {ref , onMounted ,computed} from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore ,useStudentStore } from '@/stores/store';
import { toast } from 'vue3-toastify';
const authStore = useAuthStore();
const studentStore = useStudentStore();
const router = useRouter();
const searchQuery = ref('');

const backurls=['/student-dashboard/search','/student-dashboard/view/drives','/student-dashboard/view/companies','/student-dashboard/applications'];
const backurlname=['student-drive-info']
async function handleSearch() {
  if (searchQuery.value.trim() === '') {
    toast.error('Please enter a search query.');
    return;
  }
  router.push({ name: 'student-search', query: { q: searchQuery.value } });
}
async function openNotifications() {
  await studentStore.fetchNotifications();
}
onMounted(async () => {
  if (!studentStore.studentDetails) {
  await studentStore.setStudentDetails(authStore.auth_token);
  await studentStore.fetchNotifications()
}});

const notifications = computed(() => studentStore.notifications)

const unreadCount = computed(() => {
  if (!studentStore.notifications) return 0;
  return studentStore.notifications.filter(n => !n.is_read).length
})

const downloadCsv = async (message) => {
  const parts = message.split('File: ');
  if (parts.length < 2) return; 
  
  const filename = parts[1].trim();

  try {
    const response = await fetch(`http://127.0.0.1:5000/download/${filename}`, {
      method: 'GET',
      headers:{'Authorization': `Bearer ${authStore.auth_token}`}
    });
    if (!response.ok) {
      throw new Error("Failed to download file. It may have expired.");
    }
    const blob = await response.blob();
    const downloadUrl = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(downloadUrl);

  } catch (error) {
    console.error("Download error:", error);
    alert("Could not download the file.");
  }
};

function logout(){
  authStore.clearUser();
  studentStore.clearStudentDetails();
  router.push('/login');
  toast.success('Logged out')
}
const formatDate = (dateString) => {
  if (!dateString) return '';
  const date = new Date(dateString);
  
  return date.toLocaleString('en-US', {
    month: 'short', 
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric', 
    minute: '2-digit', 
    hour12: true 
  });
};

</script>

<template>
<div class="container-fluid min-vh-100 bg-light p-2 p-md-4 m-0">
    <div class="app-layout">
    <nav class="navbar navbar-expand-lg bg-dark" data-bs-theme="dark">
      <div class="container-fluid">
        <RouterLink class="navbar-brand nav-link px-3 py-2" to="/student-dashboard" style="font-family: 'Trebuchet MS'" >Zentry</RouterLink>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
 <div class="collapse navbar-collapse" id="navbarNav">
    <div class="container-fluid light  d-flex align-items-center px-3 py-1">
    <form class="d-flex" role="search">
      <input class="form-control me-2" v-model="searchQuery" type="search" placeholder="Search"/>
      <button class="btn btn-secondary" @click.prevent="handleSearch">Search</button>
    </form>
    </div>
  <div class="navbar-nav ms-auto d-flex flex-column flex-md-row align-items-start align-items-md-center gap-3 pt-3 pt-md-0 px-3 px-md-0 pb-3 pb-md-0">
  <button
  v-if="studentStore.studentDetails?.id"
  to='/student-dashboard/notifications'
  class="btn btn-outline-light position-relative px-3 py-2" data-bs-toggle="modal" data-bs-target="#notificationsModal"
  active-class="bg-light text-dark fw-medium"
  @click="openNotifications()"
><i class="bi bi-bell"></i><span 
    v-if="unreadCount > 0" 
    class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger"
    style="font-size: 0.65rem;"
  >
    {{ unreadCount }}
    <span class="visually-hidden">unread notifications</span>
  </span>
  </button>
 <RouterLink
  v-if="studentStore.studentDetails?.id"
  :to="`/student-dashboard/profile/${studentStore.studentDetails.id}`"
  class="btn btn-outline-light px-4 py-2"
  active-class="bg-light text-dark fw-medium"
>
  Profile
</RouterLink>
    <button class="btn btn-primary px-2 py-1.5" @click="logout">
      Logout
    </button>

  </div>
</div>
</div>
</nav>
</div>
<div v-if="backurls.includes($route.path)" class="container-fluid bg-light px-4 pt-3">
  <button @click="$router.push('/student-dashboard')" class="btn btn-outline-dark mb-3">
    &larr; Back to Dashboard
  </button>
  </div>
  <div v-if="backurlname.includes($route.name)" class="container-fluid bg-light px-4 pt-3">
  <button @click="$router.back()" class="btn btn-outline-dark mb-3">
    &larr; Back
  </button>
  </div>
<RouterView v-slot="{ Component,route }">
    <transition name="fade" mode="out-in">
      <component :is="Component" :key="route.path"/>
    </transition>
</RouterView>
<div class="modal fade" id="notificationsModal" tabindex="-1" aria-labelledby="notificationsModalLabel" aria-hidden="true">
  <div class="modal-dialog modal-dialog-scrollable">
    <div class="modal-content shadow border-0">
      <div class="modal-header align-items-center bg-dark text-white border-bottom-0">
        <h6 class="modal-title mb-0 d-flex align-items-center gap-2" id="notificationsModalLabel">
          Notifications
          <span v-if="unreadCount > 0" class="badge bg-primary rounded-pill">{{ unreadCount }}</span>
        </h6>
        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close" ></button>
      </div>
      <div class="modal-body p-0">
        <div v-if="studentStore.notifications?.length === 0" class="p-5 text-center text-muted">
          You're all caught up!
        </div>
        <div v-else class="list-group list-group-flush">
          <div 
            v-for="notification in studentStore.notifications" 
            :key="notification.id"
            :class="[
              'list-group-item d-flex justify-content-between align-items-start p-3 border-start-0 border-end-0',
              notification.is_read ? 'bg-light text-muted opacity-75' : 'bg-white'
            ]"
          >
            <div class="ms-1 me-auto w-100">
  <div class="d-flex align-items-center gap-2 mb-1">
    <span 
      v-if="!notification.is_read" 
      class="bg-primary rounded-circle flex-shrink-0" 
      style="width: 8px; height: 8px;"
    ></span>
    <span :class="notification.is_read ? 'text-muted' : 'text-dark fw-medium'">
      {{ notification.message }}
    </span>
    <button
      v-if="notification.message.includes('.csv')" 
      @click.prevent="downloadCsv(notification.message)"
      class="btn btn-sm btn-success mt-2"
      download
    ><i class="bi bi-download"></i>
    </button>
    
  </div>
  <div 
    class="text-muted" 
    :class="!notification.is_read ? 'ms-3' : ''" 
    style="font-size: 0.75rem;"
  >
    {{ formatDate(notification.date_created) }}
  </div>
</div>
            <button 
  v-if="!notification.is_read"
  @click="studentStore.markAsRead(notification.id)" 
  class="btn btn-light text-success border-0 rounded-circle ms-3 flex-shrink-0 d-flex align-items-center justify-content-center p-0" 
  style="width: 32px; height: 32px;"
  title="Mark as read"
>
  <i class="bi bi-check-lg fs-5"></i>
</button>
<button
  v-if="notification.is_read"
  @click="studentStore.deleteNotification(notification.id)"
  class="btn btn-light text-danger border-0 rounded-circle ms-3 flex-shrink-0 d-flex align-items-center justify-content-center p-0"
  style="width: 32px; height: 32px;"
  title="Delete notification"
>
  <i class="bi bi-trash fs-5"></i>
</button>
            
          </div>
        </div>
      </div>
      <div v-if="notifications.length > 0" class="modal-footer justify-content-center p-3 bg-light border-top-0">
        <button v-if="unreadCount > 0" 
          type="button" 
          class="btn btn-outline-primary btn-sm w-100 rounded-pill" 
          @click="studentStore.markAllAsRead()"
        >
          Mark all as read
        </button>
        <button v-if="unreadCount === 0" 
          type="button" 
          class="btn btn-outline-primary btn-sm w-100 rounded-pill" 
          @click="studentStore.deleteAllNotifications()"
        >
          Delete all notifications
        </button>
      </div>

    </div>
  </div>
</div>
</div>
</template>
<style scoped>
.nav-link {
  transition: border-color 0.3s ease-in-out, background-color 0.3s ease-in-out;
  border: 1px solid transparent;
  border-radius: 5px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.navbar {
  background-color: rgb(35, 35, 35) !important;
  margin: 10px 10px 0px 10px;
  border-radius: 10px;
}

.navbar .nav-link {
  color: whitesmoke !important;
}

</style>
