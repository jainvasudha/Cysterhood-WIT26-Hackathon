import { query, mutation } from "./_generated/server";
import { v } from "convex/values";

export const listChats = query({
  args: { sessionId: v.string() },
  handler: async (ctx, args) => {
    const chats = await ctx.db
      .query("chats")
      .withIndex("by_session", (q) => q.eq("sessionId", args.sessionId))
      .order("desc")
      .take(20);
    return chats;
  },
});

export const listChatsByUser = query({
  args: { userId: v.string() },
  handler: async (ctx, args) => {
    const chats = await ctx.db
      .query("chats")
      .withIndex("by_user", (q) => q.eq("userId", args.userId))
      .order("desc")
      .take(20);
    return chats;
  },
});

export const getChat = query({
  args: { chatId: v.id("chats") },
  handler: async (ctx, args) => {
    return await ctx.db.get(args.chatId);
  },
});

export const createChat = mutation({
  args: {
    sessionId: v.string(),
    userId: v.optional(v.string()),
    title: v.string(),
    messages: v.array(
      v.object({
        role: v.string(),
        content: v.string(),
      })
    ),
  },
  handler: async (ctx, args) => {
    const now = Date.now();
    const chatId = await ctx.db.insert("chats", {
      sessionId: args.sessionId,
      userId: args.userId,
      title: args.title,
      messages: args.messages,
      createdAt: now,
      updatedAt: now,
    });
    return chatId;
  },
});

export const updateChat = mutation({
  args: {
    chatId: v.id("chats"),
    title: v.string(),
    messages: v.array(
      v.object({
        role: v.string(),
        content: v.string(),
      })
    ),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.chatId, {
      title: args.title,
      messages: args.messages,
      updatedAt: Date.now(),
    });
  },
});

export const deleteChat = mutation({
  args: { chatId: v.id("chats") },
  handler: async (ctx, args) => {
    await ctx.db.delete(args.chatId);
  },
});
