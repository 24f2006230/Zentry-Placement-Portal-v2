<script setup>
import {onMounted, ref} from 'vue';
import { useAuthStore } from '@/stores/store';
import { toast } from 'vue3-toastify'
import { useRouter } from 'vue-router'
const authStore=useAuthStore();
const router=useRouter();
const studentsList=ref([])

function viewStudentProfile(id) {
  router.push(`/admin-dashboard/student/${id}`);
}

async function handleStatus(username ,action){
    try{
        const response =await fetch('http://127.0.0.1:5000/user/blacklist',{
    method:'POST',
    body:JSON.stringify({
        "username":username,
        "status":action
    }),
    headers:{
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
    }})
    if (response.ok){
        toast.success("Success")
        await loadStudentsList();
    }
    }catch(e){
        toast.error("Error")
    }

}

async function loadStudentsList(){
    const response= await fetch('http://127.0.0.1:5000/admin/students',{
    headers:{
        'Authorization': `Bearer ${authStore.auth_token}`
}})
    if(response.ok){
        const data= await response.json();
        studentsList.value=data.students;
    }
}

onMounted (async () => {
    await loadStudentsList();
})
</script>

<template>
  <div class="container mt-4 mb-5">
    <div class="card border-dark shadow-sm overflow-hidden">
      <div class="card-body p-0"> 
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th scope="col" class="w-25 ps-4 py-3 text-muted">Name</th>
                <th scope="col" class="w-25 py-3 text-muted">Username</th>
                <th scope="col" class="py-3 text-muted">Status</th>
                <th scope="col" class="pe-4 py-3 text-end text-muted">Actions</th>
              </tr>
            </thead>
            <tbody class="border-top-0">
              <tr v-for="student in studentsList" :key="student.username">
                
                <td class="ps-4 fw-semibold text-dark">
                  {{ student.fname }} {{ student.lname }}
                </td>
                <td class="text-muted">
                  @{{ student.username }}
                </td>
                <td>
                  <span v-if="student.status == 'no'" class="badge rounded-pill bg-success px-3 py-2">
                    Active
                  </span>
                  <span v-if="student.status == 'yes'" class="badge rounded-pill bg-secondary px-3 py-2">
                    Blacklisted
                  </span>
                </td>
                <td class="pe-4">
                  <div class="d-flex justify-content-end gap-2 m-0">
                    <button class="btn btn-sm btn-primary px-3" @click="viewStudentProfile(student.id)">
                      View Profile
                    </button>
                    <button 
                      :class="['btn btn-sm px-3', student.status == 'yes' ? 'btn-danger' : 'btn-outline-danger']"
                      @click="handleStatus(student.username, student.status == 'yes' ? 'unblacklist' : 'blacklist')"
                    >
                      {{ student.status == 'yes' ? 'Blacklisted' : 'Blacklist' }}
                    </button>
                  </div>
                </td>
                
              </tr>
              <tr v-if="!studentsList || studentsList.length === 0">
                <td colspan="4" class="text-center text-muted py-5">
                  No students available.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
    <style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}</style>