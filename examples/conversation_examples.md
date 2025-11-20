```markdown
# Conversation Examples

## Example 1: Simple Order

**Guest**: I'd like breakfast, please.

**Agent**: Good morning! I'd be happy to help you with breakfast. I found a few breakfast options:
- Continental Breakfast ($15.99): Toast, scrambled eggs, bacon, hash browns, and coffee
- Vegetarian Breakfast ($14.99): Avocado toast, scrambled eggs (or tofu), fresh fruit, and tea

Which one would you prefer, and would you like any beverages with that?

**Guest**: Continental breakfast, and coffee please.

**Agent**: Perfect! I'll prepare your Continental Breakfast ($15.99) with coffee ($3.99). Your total is $19.98. Would you like me to confirm this order?

**Guest**: Yes, please.

**Agent**: ✓ Order confirmed! Your order ORD_GUEST001_20241201120000 has been placed. Total: $19.98. Estimated delivery time: 20 minutes. Thank you!

---

## Example 2: Dietary Conflict Detection

**Guest**: I'm vegetarian, can I get the Caesar salad?

**Agent**: I noticed you're vegetarian! The Caesar Salad contains parmesan cheese, which is vegetarian-friendly. However, I should mention it also contains eggs in the dressing. Would you like to proceed, or would you prefer our Vegetarian Pasta ($16.99) which is fully vegetarian?

**Guest**: The salad is fine, I eat eggs.

**Agent**: Great! One Caesar Salad ($12.99) coming right up. Would you like anything else with that?

**Guest**: No, that's all.

**Agent**: ✓ Order confirmed! Your order ORD_GUEST002_20241201120500 has been placed. Total: $12.99. Thank you!

---

## Example 3: Item Unavailable (Pasta Carbonara)
 
 
**Guest**: I’d like the Pasta Carbonara, please.

 
**Agent**: I apologize, but the Pasta Carbonara is currently out of stock. I can offer these dinner options instead:
 
- Vegetarian Pasta ($16.99): Marinara sauce with fresh vegetables over pasta
 
- Vegan Burger ($14.99): Plant-based patty with lettuce, tomato, and special sauce
 
Would you like to choose one of these, or should I check other dishes for you?
 
 
**Guest**: Great choice! One Vegetarian Pasta ($16.99) coming right up. Would you like anything to drink with that?
 
 
**Agent**: ✓ Order confirmed! Your order ORD_GUEST003_20241201121000 has been placed. Total: $16.99. Thank you!

---

## Example 4: Time Restriction

**Guest**: Can I get breakfast now? (at 12:30 PM)

**Agent**: I apologize, but our breakfast items are only available between 6:00 AM and 11:00 AM. However, I can offer you our lunch menu:
- Caesar Salad ($12.99)
- Grilled Chicken Sandwich ($16.99)
- Vegetarian Pasta ($16.99)

Would any of these interest you?

**Guest**: I'll have the chicken sandwich.

**Agent**: Excellent choice! One Grilled Chicken Sandwich ($16.99) coming right up. Would you like anything to drink with that?

**Guest**: Just water, thanks.

**Agent**: ✓ Order confirmed! Your order ORD_GUEST001_20241201121500 has been placed. Total: $16.99. Thank you!
