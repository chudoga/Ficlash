
function main(config) {
  // 香港节点名称匹配规则
  const hkPattern =
    '香港|港|🇭🇰|hong\\s?kong|\\bHK\\b|\\bHKG\\b';

  const hk = new RegExp(hkPattern, 'i');

  // 1. 过滤订阅中的直接代理节点
  const proxies = config.proxies || [];

  const removedNames = new Set(
    proxies
      .filter(proxy => hk.test(proxy.name || ''))
      .map(proxy => proxy.name)
  );

  config.proxies = proxies.filter(
    proxy => !removedNames.has(proxy.name)
  );

  // 2. 过滤代理提供者中的香港节点
  const providers = config['proxy-providers'] || {};

  for (const provider of Object.values(providers)) {
    if (!provider || typeof provider !== 'object') continue;

    const oldFilter = provider['exclude-filter'];

    provider['exclude-filter'] = oldFilter
      ? `(?i)(?:${oldFilter})|(?:${hkPattern})`
      : `(?i)(?:${hkPattern})`;
  }

  // 3. 找出香港专属策略组
  const groups = config['proxy-groups'] || [];

  const removedGroups = new Set(
    groups
      .filter(group => hk.test(group.name || ''))
      .map(group => group.name)
  );

  // 4. 删除香港策略组及其引用
  config['proxy-groups'] = groups
    .filter(group => !removedGroups.has(group.name))
    .map(group => {
      if (Array.isArray(group.proxies)) {
        group.proxies = group.proxies.filter(name =>
          !removedNames.has(name) &&
          !removedGroups.has(name) &&
          !hk.test(name)
        );
      }

      return group;
    });

  return config;
}
