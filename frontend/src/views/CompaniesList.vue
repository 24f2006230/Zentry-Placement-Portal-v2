<script setup>
import {onMounted, ref} from 'vue';
import { useAuthStore } from '@/stores/store';
import { toast } from 'vue3-toastify'
import { useRouter } from 'vue-router'
const authStore=useAuthStore();
const companiesList=ref([])
const router=useRouter();

function viewCompanyProfile(id) {
  router.push(`/admin-dashboard/company/${id}`);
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
        await loadCompaniesList();
    }
    }catch(e){
        toast.error("Error")
    }

}

async function loadCompaniesList(){
    const response= await fetch('http://127.0.0.1:5000/admin/companies',{
    headers:{
        'Authorization': `Bearer ${authStore.auth_token}`
}})
    if(response.ok){
        const data= await response.json();
        companiesList.value=data.companies;
    }
}

onMounted (async () => {
    await loadCompaniesList();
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
              <tr v-for="company in companiesList" :key="company.username">
                <td class="ps-4 fw-semibold text-dark">
                  {{ company.name }}
                </td>
                <td class="text-muted">
                  @{{ company.username }}
                </td>
                <td>
                  <span v-if="company.status == 'no'" class="badge rounded-pill bg-success px-3 py-2">
                    Active
                  </span>
                  <span v-if="company.status == 'yes'" class="badge rounded-pill bg-secondary px-3 py-2">
                    Blacklisted
                  </span>
                </td>
                <td class="pe-4">
                  <div class="d-flex justify-content-end gap-2 m-0">
                    <button class="btn btn-sm btn-primary px-3" @click="viewCompanyProfile(company.id)">
                      View Profile
                    </button>
                    <button 
                      :class="['btn btn-sm px-3', company.status == 'yes' ? 'btn-danger' : 'btn-outline-danger']"
                      @click="handleStatus(company.username, company.status == 'yes' ? 'unblacklist' : 'blacklist')"
                    >
                      {{ company.status == 'yes' ? 'Blacklisted' : 'Blacklist' }}
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!companiesList || companiesList.length === 0">
                <td colspan="4" class="text-center text-muted py-5">
                  <i class="bi bi-buildings fs-4 d-block mb-2"></i>
                  No companies available.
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