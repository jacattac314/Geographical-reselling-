import client from './client';

export async function sendMessage(
  listingId: number,
  messageText: string,
  phoneNumber?: string
) {
  const resp = await client.post('/messages/send', {
    listing_id: listingId,
    message_text: messageText,
    phone_number: phoneNumber,
  });
  return resp.data;
}
