 
pragma solidity ^0.8.0;

interface IPriceProvider {
    function getLatestPrice(address token) external view returns (uint256);
}

contract TokenCollateralManager {
    address public priceProvider;
    mapping(address => uint256) public tokenBalances;

    constructor(address _priceProvider) {
        priceProvider = _priceProvider;
    }

    function depositCollateral(address token, uint256 amount) external {
        require(amount > 0, "Amount must be greater than zero");
        tokenBalances[token] += amount;
    }

    function getCollateralValue(address token) public view returns (uint256) {
        uint256 price = IPriceProvider(priceProvider).getLatestPrice(token);
        require(price > 0, "Invalid price");
        return tokenBalances[token] * price;
    }

    function withdrawCollateral(address token, uint256 amount) external {
        require(amount > 0, "Amount must be greater than zero");
        require(tokenBalances[token] >= amount, "Insufficient collateral");
        tokenBalances[token] -= amount;
    }
}