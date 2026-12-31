#include <linux/etherdevice.h>
#include <linux/bitfield.h>
#include "dsa_priv.h"

#define RTL8_4_TAG_LEN 8
#define RTL8_4_PROTOCOL 0x0400
#define RTL8_4_ETHERTYPE 0x8899

static struct sk_buff *rtl8_4_tag_xmit(struct sk_buff *skb,
				     struct net_device *dev)
{
	struct dsa_port *dp = dsa_slave_to_port(dev);
	__be16 *tag;

	if (skb_cow_head(skb, RTL8_4_TAG_LEN) < 0)
		return NULL;

	skb_push(skb, RTL8_4_TAG_LEN);
	memmove(skb->data, skb->data + RTL8_4_TAG_LEN, 2 * ETH_ALEN);
	tag = (__be16 *)(skb->data + 2 * ETH_ALEN);
	tag[0] = htons(RTL8_4_ETHERTYPE);
	tag[1] = htons(RTL8_4_PROTOCOL);
	tag[2] = htons(BIT(5));
	tag[3] = htons(BIT(dp->index));
	return skb;
}

static struct sk_buff *rtl8_4_tag_rcv(struct sk_buff *skb,
				    struct net_device *dev,
				    struct packet_type *packet_type)
{
	__be16 *tag;
	int port;

	if (!pskb_may_pull(skb, RTL8_4_TAG_LEN))
		return NULL;

	tag = (__be16 *)(skb->data - 2);
	if (tag[0] != htons(RTL8_4_ETHERTYPE) ||
	    (ntohs(tag[1]) & 0xff00) != RTL8_4_PROTOCOL)
		return NULL;

	port = ntohs(tag[3]) & 0x000f;
	skb->dev = dsa_master_find_slave(dev, 0, port);
	if (!skb->dev)
		return NULL;

	skb_pull_rcsum(skb, RTL8_4_TAG_LEN);
	memmove(skb->data - ETH_HLEN,
		skb->data - ETH_HLEN - RTL8_4_TAG_LEN, 2 * ETH_ALEN);
	return skb;
}

const struct dsa_device_ops rtl8_4_netdev_ops = {
	.xmit = rtl8_4_tag_xmit,
	.rcv = rtl8_4_tag_rcv,
};
