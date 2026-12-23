<?php
/**
 * UAE addresses in WooCommerce: an emirate list in English and Arabic, and the label "Emirate".
 *
 * WooCommerce core already hides the postcode for the UAE; it has no list of emirates, so the
 * state box is free text. Put this file in wp-content/mu-plugins/ or paste it into a small plugin.
 * The codes are the ones Shopify, Google's address data and ISO 3166-2 use.
 *
 * Source: Taza (https://taza.ae), uae-address-kit. MIT licence.
 * Written against the filters of WooCommerce trunk as read on 2026-12-23; not run on a live shop by us.
 */

defined( 'ABSPATH' ) || exit;

add_filter( 'woocommerce_states', function ( $states ) {
	$arabic       = 0 === strpos( determine_locale(), 'ar' );
	$states['AE'] = $arabic
		? array(
			'AZ' => 'أبوظبي',
			'DU' => 'دبي',
			'SH' => 'الشارقة',
			'AJ' => 'عجمان',
			'UQ' => 'أم القيوين',
			'RK' => 'رأس الخيمة',
			'FU' => 'الفجيرة',
		)
		: array(
			'AZ' => 'Abu Dhabi',
			'DU' => 'Dubai',
			'SH' => 'Sharjah',
			'AJ' => 'Ajman',
			'UQ' => 'Umm Al Quwain',
			'RK' => 'Ras Al Khaimah',
			'FU' => 'Fujairah',
		);
	return $states;
} );

add_filter( 'woocommerce_get_country_locale', function ( $locale ) {
	$arabic                            = 0 === strpos( determine_locale(), 'ar' );
	$locale['AE']['state']['required'] = true;
	$locale['AE']['state']['label']    = $arabic ? 'الإمارة' : 'Emirate';
	// Core already sets these two; repeated here so that the rule survives a theme that resets locales.
	$locale['AE']['postcode']['required'] = false;
	$locale['AE']['postcode']['hidden']   = true;
	return $locale;
} );
