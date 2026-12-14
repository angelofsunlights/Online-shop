const ShopAPI = {
  async request(url, options={}){
    const response = await fetch(url,{headers:{"Content-Type":"application/json",...(options.headers||{})},...options});
    const data = await response.json().catch(()=>({}));
    if(!response.ok) throw new Error(data.error || "Request failed");
    return data;
  },
  getProducts(){ return this.request("/api/products"); },
  login(username,password){ return this.request("/api/login",{method:"POST",body:JSON.stringify({username,password})}); },
  register(username,password){ return this.request("/api/register",{method:"POST",body:JSON.stringify({username,password})}); },
  addProduct(token,product){ return this.request("/api/products",{method:"POST",headers:{Authorization:"Bearer "+token},body:JSON.stringify(product)}); },
  deleteProduct(token,id){ return this.request("/api/products/"+id,{method:"DELETE",headers:{Authorization:"Bearer "+token}}); },
  changePassword(token,password){ return this.request("/api/change-password",{method:"POST",headers:{Authorization:"Bearer "+token},body:JSON.stringify({password})}); },
  createOrder(token,items){ return this.request("/api/orders",{method:"POST",headers:{Authorization:"Bearer "+token},body:JSON.stringify({items})}); }
};
