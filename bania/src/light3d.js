// Щоб телефон не грівся: менше точок на дотикових екранах, а якщо кадри все одно запізнюються, ще менше
const touch=matchMedia('(pointer:coarse)').matches;
export const ratio3=(max,phone=1.5)=>Math.min(devicePixelRatio||1,touch?Math.min(max,phone):max);
export const pace=R=>{let n=0,k=0;return dt=>{if(k>1||!dt)return;n=dt>.045?n+1:Math.max(0,n-1);if(n>14){n=0;k++;R.setPixelRatio(R.getPixelRatio()*.72)}}};
