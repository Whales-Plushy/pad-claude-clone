package com.claudebiz.launcher

import android.app.Activity
import android.content.pm.LauncherActivityInfo
import android.content.pm.LauncherApps
import android.os.Bundle
import android.os.Process
import android.os.UserHandle
import android.os.UserManager
import android.util.Log
import android.widget.Toast

/**
 * Launches the Claude app that lives in the work profile (made with Shelter), then finishes at once.
 * Nothing is hard-coded about the device: the work profile is found from UserManager, and the Claude
 * package is found by looking for an Anthropic launcher activity in that profile.
 */
class LaunchActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        try {
            launch()
        } catch (e: Exception) {
            Log.e(TAG, "launch failed", e)
            toast("Claude 실행 실패 (${e.javaClass.simpleName}): ${e.message}")
        }
        finish()
        overridePendingTransition(0, 0)
    }

    private fun launch() {
        val userManager = getSystemService(UserManager::class.java)
        val launcherApps = getSystemService(LauncherApps::class.java)
        val me = Process.myUserHandle()

        val others = userManager.userProfiles.filter { it != me }
        Log.i(TAG, "profiles: ${userManager.userProfiles}, self: $me")
        if (others.isEmpty()) {
            toast("업무 프로필을 찾을 수 없습니다")
            return
        }

        // Look for Claude in every other profile; the work profile is normally the only one.
        var pausedProfile = false
        for (user in others) {
            if (userManager.isQuietModeEnabled(user)) {
                pausedProfile = true
                Log.i(TAG, "$user is paused")
                continue
            }
            val activity = findClaude(launcherApps, user) ?: continue
            Log.i(TAG, "starting ${activity.componentName} in $user")
            launcherApps.startMainActivity(activity.componentName, user, intent?.sourceBounds, null)
            return
        }

        toast(
            if (pausedProfile) "업무 프로필이 일시중지 상태입니다"
            else "업무 프로필에 Claude가 설치되어 있지 않습니다"
        )
    }

    private fun findClaude(launcherApps: LauncherApps, user: UserHandle): LauncherActivityInfo? {
        val anthropic = launcherApps.getActivityList(null, user)
            .filter { it.componentName.packageName.startsWith("com.anthropic.") }
        Log.i(TAG, "anthropic activities in $user: ${anthropic.map { it.componentName }}")
        // Prefer the main Claude app if more than one Anthropic app is installed.
        return anthropic.firstOrNull { it.componentName.packageName == "com.anthropic.claude" }
            ?: anthropic.firstOrNull()
    }

    private fun toast(msg: String) =
        Toast.makeText(applicationContext, msg, Toast.LENGTH_LONG).show()

    companion object { private const val TAG = "ClaudeBiz" }
}
