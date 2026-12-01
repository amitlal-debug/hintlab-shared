 

pragma solidity ^0.8.0;

import '@chainlink/contracts/src/v0.8/interfaces/AggregatorV3Interface.sol';

contract MultiOracle {
    AggregatorV3Interface internal priceFeed1;
    AggregatorV3Interface internal priceFeed2;

    constructor(address _priceFeed1, address _priceFeed2) {
        priceFeed1 = AggregatorV3Interface(_priceFeed1);
        priceFeed2 = AggregatorV3Interface(_priceFeed2);
    }

    function getAveragePrice() public view returns (uint256) {
        (, int price1, , , ) = priceFeed1.latestRoundData();
        (, int price2, , , ) = priceFeed2.latestRoundData();
        require(price1 > 0 && price2 > 0, "Invalid price data");
        return uint256((price1 + price2) / 2);
    }
}