import { api } from "./client";

/* AUTH (no role sent from UI) */
export const registerUser = (payload) => api.post("/auth/register", payload);
export const loginUser = (payload) => api.post("/auth/login", payload);

/* EVENTS */
export const listEvents = (activeOnly = true) =>
  api.get(`/events${activeOnly ? "?active_only=true" : ""}`);
export const getEvent = (id) => api.get(`/events/${id}`);
export const createEvent = (payload) => api.post("/events", payload);
export const updateEvent = (id, payload) => api.put(`/events/${id}`, payload);

/* TICKET TYPES */
export const listTicketTypesByEvent = (eventId) =>
  api.get(`/events/${eventId}/ticket-types`);
export const createTicketType = (eventId, payload) =>
  api.post(`/events/${eventId}/ticket-types`, payload);
export const updateTicketType = (ticketTypeId, payload) =>
  api.put(`/ticket-types/${ticketTypeId}`, payload);

/* ORDERS / PAYMENTS */
export const createOrder = (payload) => api.post("/orders", payload);
export const getOrder = (orderId) => api.get(`/orders/${orderId}`);
export const listOrderTickets = (orderId) => api.get(`/orders/${orderId}/tickets`);
export const initiateMpesaPayment = (payload) => api.post("/payments/mpesa", payload);

/* ME */
export const getMyOrders = () => api.get("/me/orders");
export const claimOrder = (payload) => api.post("/me/claim-order", payload);