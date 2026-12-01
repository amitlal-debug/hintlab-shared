 
pragma solidity 0.8.4;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/math/SafeCast.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract RCTreasury {
    mapping(address => bool) public isForeclosed;
    mapping(address => uint128) public userDeposit;

    function collectRentUser(address user, uint256 timestamp) public {
        uint256 rentOwed = calculateRent(user, timestamp);

        if (rentOwed > userDeposit[user]) {
            isForeclosed[user] = true;
        } else {
            userDeposit[user] -= SafeCast.toUint128(rentOwed);
        }
    }

    function payout(address user, uint256 amount) public {
        userDeposit[user] += SafeCast.toUint128(amount);
    }

    function calculateRent(address user, uint256 timestamp) internal pure returns (uint256) {
        return timestamp * 1000;  
    }
}